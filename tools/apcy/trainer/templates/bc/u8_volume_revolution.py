r"""Variants for Calculus BC, ``bc-u8-volume-revolution``.

The stem states the region by its bounding graphs and lines and names the axis. ``t1`` asks which
integral gives the volume, ``t2`` for the volume. Easy is disks about the x-axis or the y-axis,
medium washers about the x-axis or the y-axis, hard a line y = k or x = k.

``draw`` adds up disks: it squares the two radii of the region as polynomials with fractional
powers and integrates term by term, in y where the axis is vertical. ``solve`` reads the printed
region and axis and works in x alone, by quadrature: the area of each thin vertical strip times
the length of the path of its middle about the axis (Pappus), which for a vertical axis is a
cylinder shell. It never squares a radius and never solves for x in terms of y. It then
evaluates each printed integral or value and takes those that agree.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    formulas,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import PI, chosen, drawn, match, work
from apcy.trainer.templates.bc._u5_u8 import CONTENT

SKILL = "bc-u8-volume-revolution"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SQUARE = "radius-not-squared"
HOLE = "washer-difference"
AXIS = "radius-from-axis"
VARIABLE = "wrong-variable"

WHICH = "Which integral gives the volume of the solid?"
HOW_MUCH = "What is the volume of the solid?"


# -- the region and its graphs, as draw knows them ---------------------------------------


@dataclass(frozen=True)
class Graph:
    """A side of a region: its print and its terms ``{power: coefficient}``."""

    tex: str
    terms: dict


def _graph(tex: str, *terms) -> Graph:
    return Graph(tex, {Fraction(p): Fraction(c) for p, c in terms if c})


def _number(value) -> Graph:
    value = Fraction(value)
    return _graph(mathwrite.number(value), (0, value))


def _plus(*graphs_and_signs) -> dict:
    total: dict = {}
    for terms, sign in graphs_and_signs:
        for power, coefficient in terms.items():
            total[power] = total.get(power, 0) + sign * coefficient
    return {p: c for p, c in total.items() if c}


def _times(first: dict, second: dict) -> dict:
    total: dict = {}
    for p, a in first.items():
        for q, b in second.items():
            total[p + q] = total.get(p + q, 0) + a * b
    return {p: c for p, c in total.items() if c}


def _root(value: int, order: int) -> int:
    found = round(value ** (1 / order))
    if found**order != value:
        raise Reject("an irrational limit")
    return found


def _at(x: Fraction, power: Fraction) -> Fraction:
    x = Fraction(x)
    top = _root(x.numerator, power.denominator)
    bottom = _root(x.denominator, power.denominator)
    return Fraction(top, bottom) ** power.numerator


def _exact(terms: dict, low, high) -> Fraction:
    """The integral of the terms from ``low`` to ``high``."""
    return sum(
        (c * (_at(high, p + 1) - _at(low, p + 1)) / (p + 1) for p, c in terms.items()),
        Fraction(0),
    )


def _rings(outer: Graph, inner: Graph, axis: int = 0) -> dict:
    """(outer - axis)^2 - (inner - axis)^2."""
    shift = ({Fraction(0): Fraction(axis)}, -1)
    first = _plus((outer.terms, 1), shift)
    second = _plus((inner.terms, 1), shift)
    return _plus((_times(first, first), 1), (_times(second, second), -1))


@dataclass(frozen=True)
class Region:
    """Between ``top`` and ``bottom`` for x in [a, b]; between ``right`` and ``left`` for y in
    [c, d] where draw revolves about a vertical line."""

    words: str
    top: Graph
    bottom: Graph
    a: int
    b: int
    right: Graph
    left: Graph
    c: int
    d: int
    name: str


def _enclosed(rng: Random, first: Graph, second: Graph, quadrant: bool) -> str:
    one, two = rng.sample((first, second), 2)
    where = "in the first quadrant " if quadrant else ""
    return (
        rf"Let \(R\) be the region {where}enclosed by the graphs of \(y = {one.tex}\) and "
        rf"\(y = {two.tex}\)."
    )


def _line_parabola(rng: Random, m: int, p: int) -> Region:
    """y = mx over y = x^2/p, p a square."""
    top = _graph(mathwrite.term(m, "x"), (1, m))
    bottom = _graph("x^{2}" if p == 1 else rf"\frac{{x^{{2}}}}{{{p}}}", (2, Fraction(1, p)))
    half = _root(p, 2)
    right = _graph(mathwrite.term(half, r"\sqrt{y}"), (Fraction(1, 2), half))
    left = _graph("y" if m == 1 else rf"\frac{{y}}{{{m}}}", (1, Fraction(1, m)))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, m * p, right, left, 0, m * m * p, f"parabola {m} {p}")


def _line_root(rng: Random, k: int) -> Region:
    """y = sqrt(x) over y = x/k."""
    top = _graph(r"\sqrt{x}", (Fraction(1, 2), 1))
    bottom = _graph("x" if k == 1 else rf"\frac{{x}}{{{k}}}", (1, Fraction(1, k)))
    right = _graph(mathwrite.term(k, "y"), (1, k))
    left = _graph("y^{2}", (2, 1))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, k * k, right, left, 0, k, f"root {k}")


def _root_over(rng: Random, r: int, m: int) -> Region:
    """y = rm sqrt(x) over y = mx."""
    k = r * m
    top = _graph(mathwrite.term(k, r"\sqrt{x}"), (Fraction(1, 2), k))
    bottom = _graph(mathwrite.term(m, "x"), (1, m))
    right = _graph("y" if m == 1 else rf"\frac{{y}}{{{m}}}", (1, Fraction(1, m)))
    left = _graph(rf"\frac{{y^{{2}}}}{{{k * k}}}", (2, Fraction(1, k * k)))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, r * r, right, left, 0, m * r * r, f"over {r} {m}")


def _cubic_line(rng: Random, k: int) -> Region:
    """y = k^2 x over y = x^3 in the first quadrant."""
    top = _graph(mathwrite.term(k * k, "x"), (1, k * k))
    bottom = _graph("x^{3}", (3, 1))
    right = _graph(r"\sqrt[3]{y}", (Fraction(1, 3), 1))
    left = _graph("y" if k == 1 else rf"\frac{{y}}{{{k * k}}}", (1, Fraction(1, k * k)))
    words = _enclosed(rng, top, bottom, True)
    return Region(words, top, bottom, 0, k, right, left, 0, k**3, f"cubic {k}")


def _under_line(rng: Random, c: int, end: int) -> Region:
    """A level line over y = x^2 + c, from the y-axis: for the x-axis alone."""
    h = end * end + c
    top = _number(h)
    bottom = _graph(mathwrite.polynomial({2: 1, 0: c}), (2, 1), (0, c))
    words = (
        rf"Let \(R\) be the region in the first quadrant bounded by the graph of "
        rf"\(y = {bottom.tex}\), the line \(y = {h}\), and the \(y\)-axis."
    )
    return Region(words, top, bottom, 0, end, top, bottom, 0, 0, f"level {c} {end}")


def _two_parabolas(rng: Random, k: int) -> Region:
    """y = 2kx - x^2 over y = x^2: for the x-axis alone."""
    top = _graph(mathwrite.polynomial({2: -1, 1: 2 * k}), (2, -1), (1, 2 * k))
    bottom = _graph("x^{2}", (2, 1))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, k, top, bottom, 0, 0, f"parabolas {k}")


# Regions whose sides are also graphs of x in terms of y.
_BOTH_WAYS = (
    *((_line_parabola, m, p) for m in (1, 2, 3, 4) for p in (1, 4, 9)),
    *((_line_root, k) for k in (1, 2, 3, 4)),
    *((_root_over, r, m) for r in (2, 3) for m in (1, 2, 3)),
    *((_cubic_line, k) for k in (1, 2, 3)),
)
_ABOUT_X = (
    *((_under_line, c, end) for c in (0, 1, 2, 3) for end in (1, 2, 3)),
    *((_two_parabolas, k) for k in (1, 2, 3, 4)),
)


def _between(rng: Random, shapes: tuple, fits=lambda region: True) -> Region:
    """A region of one of the shapes that ``fits``; the shape is drawn before its numbers."""
    builders = sorted({row[0] for row in shapes}, key=lambda f: f.__name__)
    builder = rng.choice(builders)
    rows = [row for row in shapes if row[0] is builder]
    for _ in range(100):
        row = rng.choice(rows)
        region = builder(rng, *row[1:])
        if fits(region):
            return region
    raise Reject("no region of this shape fits")


def _small(region: Region) -> bool:
    return region.b <= 9 and region.d <= 9


# -- printing ------------------------------------------------------------------


def _squared(tex: str) -> str:
    bare = tex in ("x", "y") or tex.isdigit()
    return rf"{tex}^{{2}}" if bare else rf"\left({tex}\right)^{{2}}"


def _integral(low, high, body: str, var: str = "x", pi: bool = True) -> str:
    head = rf"{PI} " if pi else ""
    return rf"{head}\int_{{{low}}}^{{{high}}} {body}\,d{var}"


def _less(outer: str, inner: str) -> str:
    """outer^2 - inner^2, in one bracket."""
    return rf"\left({_squared(outer)} - {_squared(inner)}\right)"


def _revolved(region_words: str, axis: str) -> str:
    return rf"{region_words} \(R\) is revolved about {axis}."


X_AXIS = r"the \(x\)-axis"
Y_AXIS = r"the \(y\)-axis"


def _line(name: str, value: int) -> str:
    return rf"the line \({name} = {value}\)"


def _picked(rng: Random, key: str, pool: list) -> list:
    """Three of ``pool``. The key's place by value is drawn and held; its places by length and by
    what it shares with the others are drawn and come as near as the pool allows."""
    seen, rows = [mathread.read_expr(key)()], []
    for row in pool:
        value = mathread.read_expr(row[0])()
        if not any(mathread.close(value, other) for other in seen):
            seen.append(value)
            rows.append((value, row))
    wanted = [rng.randrange(4) for _ in range(3)]
    triples = list(itertools.combinations(rows, 3))
    rng.shuffle(triples)
    if not triples:
        raise Reject("fewer than three different wrong options")

    def distance(triple: tuple) -> float:
        options = [[math(key)], *([math(row[0])] for _, row in triple)]
        above = sum(value > seen[0] for value, _ in triple)
        total = 3 * abs(above - wanted[0])
        orders = ((distract.lengths, 2), (distract.sharing, 3))
        for (score, weight), place in zip(orders, wanted[1:]):
            scores = score(options)
            higher = sum(other > scores[0] for other in scores)
            total += weight * abs(higher + (scores.count(scores[0]) - 1) / 2 - place)
        return total

    return [row for _, row in min(triples, key=distance)]


def _which(
    rng: Random, stem: str, key: str, why: str, pool: list, explanation: list, identity: str
) -> Draft:
    """A choice among printed integrals: the key and three of ``pool`` ``(tex, feedback, trap)``."""
    return Draft(
        stem=[paragraph(stem), paragraph(WHICH)],
        answer=distract.choices(key, _picked(rng, key, pool), why=why, show=math),
        explanation=explanation,
        identity=identity,
    )


def _whole_square(low, high, body: str, var: str = "x") -> str:
    return rf"{PI} \left(\int_{{{low}}}^{{{high}}} {body}\,d{var}\right)^{{2}}"


def _round(low, high, body: str, var: str = "x") -> str:
    return rf"2{PI} \int_{{{low}}}^{{{high}}} {body}\,d{var}"


def _plain(tex: str) -> str:
    """A side as an integrand of its own."""
    summed = " + " in tex or " - " in tex or tex.startswith("-")
    return rf"\left({tex}\right)" if summed else tex


# -- t1: which integral --------------------------------------------------------

NOT_SQUARED = r"The area of a disk is \(\pi r^{2}\), and here the radius is not squared."
OUTSIDE = (
    r"This squares the whole integral. Each disk's radius has to be squared inside the integral."
)
AROUND = r"\(2\pi r\) is the length of a circle. The area of a disk is \(\pi r^{2}\)."


DOUBLED = r"The factor is \(\pi\), not \(2\pi\): a disk's area is \(\pi r^{2}\)."
DIAMETER = "This uses the diameter of each disk as its radius."


def _twice(tex: str) -> str:
    return rf"\left(2{_plain(tex) if ' ' in tex else tex}\right)^{{2}}"


def _under(rng: Random) -> tuple:
    """A graph above the x-axis over [a, b]: (graph, a, b, words)."""
    kind = rng.choice(("square", "root", "exp", "line"))
    if kind == "square":
        c = rng.randint(1, 5)
        top = _graph(rf"x^{{2}} + {c}", (2, 1), (0, c))
        a, b = rng.choice(((0, 1), (0, 2), (1, 2), (1, 3), (0, 3), (2, 3)))
    elif kind == "root":
        c = rng.randint(1, 8)
        top = _graph(rf"\sqrt{{x + {c}}}")
        a, b = rng.choice(((0, 2), (0, 4), (1, 3), (1, 5), (0, 6), (2, 7)))
    elif kind == "exp":
        top = _graph(rng.choice(("e^{x}", "e^{-x}", r"e^{\frac{x}{2}}", "e^{2x}")))
        a, b = rng.choice(((0, 1), (0, 2), (1, 2), (1, 3)))
    else:
        m, c = rng.randint(1, 4), rng.randint(1, 5)
        top = _graph(mathwrite.linear(m, c), (1, m), (0, c))
        a, b = rng.choice(((0, 1), (0, 2), (1, 2), (1, 3), (0, 3), (1, 4)))
    words = (
        rf"Let \(R\) be the region bounded by the graph of \(y = {top.tex}\), the \(x\)-axis, "
        rf"and the lines \(x = {a}\) and \(x = {b}\)."
    )
    return top, a, b, words


def _which_disk_x(rng: Random) -> Draft:
    top, a, b, words = _under(rng)
    squared, plain = _squared(top.tex), _plain(top.tex)
    key = _integral(a, b, squared)
    pool = [
        (_integral(a, b, plain), NOT_SQUARED, SQUARE),
        (_whole_square(a, b, plain), OUTSIDE, SQUARE),
        (
            rf"\left(\int_{{{a}}}^{{{b}}} {plain}\,dx\right)^{{2}}",
            r"This squares the area of \(R\). Square the radius inside the integral, and keep "
            r"the \(\pi\) of the disk.",
            SQUARE,
        ),
        (_round(a, b, plain), AROUND, SQUARE),
        (_round(a, b, squared), DOUBLED, SQUARE),
        (_integral(a, b, _twice(top.tex)), DIAMETER, SQUARE),
        (
            _integral(a, b, squared, pi=False),
            r"The factor \(\pi\) of the disk's area is missing.",
            None,
        ),
        (
            _integral(a, b, plain, pi=False),
            r"This is the area of \(R\), not the volume of the solid.",
            SQUARE,
        ),
    ]
    return _which(
        rng,
        _revolved(words, X_AXIS),
        key,
        "Each cross section is a disk of radius equal to the height of the graph.",
        pool,
        [*work("A cut across the x-axis is a disk whose radius is the height of the graph.", key)],
        f"disk x {top.tex} {a} {b}",
    )


def _cap(rng: Random) -> tuple:
    """The region left of a rising graph: (graph in x, x as a graph in y, height, xh, words)."""
    kind = rng.choice(("square", "cube", "root", "line"))
    if kind == "square":
        h = rng.choice((4, 9, 16, 25))
        bound = _graph("x^{2}", (2, 1))
        inverse = _graph(r"\sqrt{y}", (Fraction(1, 2), 1))
        end = _root(h, 2)
    elif kind == "cube":
        h = rng.choice((8, 27, 64))
        bound = _graph("x^{3}", (3, 1))
        inverse = _graph(r"\sqrt[3]{y}", (Fraction(1, 3), 1))
        end = _root(h, 3)
    elif kind == "root":
        h = rng.choice((2, 3, 4, 5))
        bound = _graph(r"\sqrt{x}", (Fraction(1, 2), 1))
        inverse = _graph("y^{2}", (2, 1))
        end = h * h
    else:
        k = rng.choice((2, 3, 4))
        end = rng.randint(1, 4)
        h = k * end
        bound = _graph(mathwrite.term(k, "x"), (1, k))
        inverse = _graph(rf"\frac{{y}}{{{k}}}", (1, Fraction(1, k)))
    words = (
        rf"Let \(R\) be the region in the first quadrant bounded by the graph of "
        rf"\(y = {bound.tex}\), the line \(y = {h}\), and the \(y\)-axis."
    )
    return bound, inverse, h, end, words


def _in_y(tex: str) -> str:
    """The formula of a graph in x with y written for x."""
    return tex.replace("x", "y")


def _which_disk_y(rng: Random) -> Draft:
    bound, inverse, h, end, words = _cap(rng)
    squared, once = _squared(inverse.tex), inverse.tex
    key = _integral(0, h, squared, "y")
    pool = [
        (_integral(0, h, once, "y"), NOT_SQUARED, SQUARE),
        (_whole_square(0, h, once, "y"), OUTSIDE, SQUARE),
        (_round(0, h, once, "y"), AROUND, SQUARE),
        (_round(0, h, squared, "y"), DOUBLED, SQUARE),
        (_integral(0, h, _twice(inverse.tex), "y"), DIAMETER, SQUARE),
        (
            _integral(0, end, squared, "y"),
            rf"With \(dy\) the limits are values of y, from 0 to {h}. {end} is an x-value.",
            VARIABLE,
        ),
        (
            _integral(0, end, _squared(bound.tex)),
            r"This turns the area under the graph about the \(x\)-axis.",
            VARIABLE,
        ),
        (
            _integral(0, h, _squared(_in_y(bound.tex)), "y"),
            r"The radius is a value of x. Solve the equation of the graph for x first.",
            VARIABLE,
        ),
        (
            _integral(0, h, _squared_gap(str(end), inverse.tex), "y"),
            rf"This measures the radius from the line \(x = {end}\), not from the y-axis.",
            AXIS,
        ),
    ]
    # two slips at once, so that the key is not the option all the others are built from
    pool += [
        (
            _integral(0, end, once, "y"),
            "The limits are values of x, and the radius is not squared.",
            SQUARE,
        ),
        (
            _round(0, end, once, "y"),
            r"This has \(2\pi r\), a circumference, for the disk's area, and limits that are "
            "values of x.",
            SQUARE,
        ),
        (
            _integral(0, end, _squared(_in_y(bound.tex)), "y"),
            "The radius is a value of x, and with \\(dy\\) the limits are values of y.",
            VARIABLE,
        ),
    ]
    return _which(
        rng,
        _revolved(words, Y_AXIS),
        key,
        "The disks are stacked along the y-axis, each with radius equal to x.",
        pool,
        [
            *work(
                rf"Cut across the y-axis. Each cut is a disk of radius \(x = {inverse.tex}\), for "
                rf"y from 0 to {h}.",
                key,
            )
        ],
        f"disk y {bound.tex} {h}",
    )


HOLE_ADDED = "The hole was added. It has to be taken away."
EXCHANGED = "The radii are exchanged. The graph farther from the axis gives the outer radius."
NO_HOLE = "This is the solid without its hole."
TOO_SOON = (
    r"This is one disk of radius equal to the gap. A washer has area \(\pi R^{2} - \pi r^{2}\)."
)


def _washer_pool(rng: Random, outer: str, inner: str, low: int, high: int, var: str) -> list:
    """Wrong integrals with the right limits. The exchanged radii, whose value is the key's
    negative, come in half the draws."""
    gap = rf"\left({outer} - {_plain(inner)}\right)"
    return [
        (_integral(low, high, _squared_gap(outer, inner), var), TOO_SOON, HOLE),
        _bare_gap(low, high, outer, inner, var),
        _squared_after(low, high, outer, inner, var),
        (
            _integral(low, high, rf"\left({_squared(outer)} + {_squared(inner)}\right)", var),
            HOLE_ADDED,
            HOLE,
        ),
        *(
            [(_integral(low, high, _less(inner, outer), var), EXCHANGED, HOLE)]
            if rng.random() < 0.5
            else []
        ),
        (_integral(low, high, _squared(outer), var), NO_HOLE, HOLE),
        (
            _integral(low, high, rf"\left({outer} + {_plain(inner)}\right)^{{2}}", var),
            "This squares the sum of the radii. Square each, then subtract.",
            HOLE,
        ),
        (
            _round(low, high, _less(outer, inner), var),
            r"The factor is \(\pi\), not \(2\pi\): a disk's area is \(\pi r^{2}\).",
            SQUARE,
        ),
        (
            _integral(low, high, gap, var),
            r"This is \(\pi\) times the area of \(R\). Each radius has to be squared.",
            SQUARE,
        ),
    ]


def _bare_gap(low, high, outer: str, inner: str, var: str) -> tuple:
    """The gap squared, with the factor pi left out as well."""
    return (
        _integral(low, high, _squared_gap(outer, inner), var, pi=False),
        r"The radii were subtracted before squaring, and \(\pi\) is missing.",
        HOLE,
    )


def _squared_gap(outer: str, inner: str) -> str:
    return rf"\left({outer} - {_plain(inner)}\right)^{{2}}"


def _which_washer_x(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS + _ABOUT_X)
    outer, inner = r.top.tex, r.bottom.tex
    key = _integral(r.a, r.b, _less(outer, inner))
    pool = _washer_pool(rng, outer, inner, r.a, r.b, "x")
    pool.append(
        (
            _integral(r.a, r.b, _less(outer, inner), pi=False),
            r"The factor \(\pi\) of each disk's area is missing.",
            None,
        )
    )
    if r.d and r.d != r.b:
        pool.append(
            (
                _integral(r.c, r.d, _less(outer, inner)),
                r"These limits are y-values of the meeting points. With \(dx\) the limits are "
                "x-values.",
                VARIABLE,
            )
        )
    return _which(
        rng,
        _revolved(r.words, X_AXIS),
        key,
        "A washer is the outer disk less the hole, each squared on its own.",
        pool,
        [
            *work(
                rf"For x from {r.a} to {r.b}, \(y = {outer}\) is farther from the x-axis than "
                rf"\(y = {inner}\).",
                key,
            )
        ],
        f"washer x {r.name}",
    )


def _which_washer_y(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS)
    outer, inner = r.right.tex, r.left.tex
    key = _integral(r.c, r.d, _less(outer, inner), "y")
    pool = _washer_pool(rng, outer, inner, r.c, r.d, "y")
    pool.append(
        (
            _integral(r.a, r.b, _less(r.top.tex, r.bottom.tex)),
            "This turns the region about the x-axis, not about the y-axis.",
            VARIABLE,
        )
    )
    if r.b != r.d:
        pool.append(
            (
                _integral(r.a, r.b, _less(outer, inner), "y"),
                r"These limits are x-values of the meeting points. With \(dy\) the limits are "
                "y-values.",
                VARIABLE,
            )
        )
    return _which(
        rng,
        _revolved(r.words, Y_AXIS),
        key,
        "About the y-axis the radii are x-values, written in terms of y.",
        pool,
        [
            *work(
                rf"Cut across the y-axis. For y from {r.c} to {r.d} the outer radius is "
                rf"\(x = {outer}\) and the inner radius \(x = {inner}\).",
                key,
            )
        ],
        f"washer y {r.name}",
    )


def _squared_after(low, high, outer: str, inner: str, var: str) -> tuple:
    """Each radius integrated and then squared."""
    body = (
        rf"{_whole_square(low, high, _plain(outer), var)} - "
        rf"{_whole_square(low, high, _plain(inner), var)}"
    )
    return body, "This integrates each radius and squares afterward. Square inside.", SQUARE


def _axis_below(rng: Random, outer: str, inner: str) -> tuple:
    """A line at -p, beyond both graphs: (axis, the key's integrand, wrong integrands)."""
    p = rng.randint(1, 4)
    far, near = f"{outer} + {p}", f"{inner} + {p}"
    less_far, less_near = f"{outer} - {p}", f"{inner} - {p}"
    pool = [
        (
            _less(less_far, less_near),
            rf"A distance to the line at \(-{p}\) adds {p} to the coordinate. This subtracts it.",
            AXIS,
        ),
        (_less(far, inner), "The inner radius is measured from the axis too, not from 0.", AXIS),
        (
            _less(less_far, inner),
            rf"Both radii must be measured from the line at \(-{p}\), which adds {p} to each "
            "coordinate.",
            AXIS,
        ),
        (
            _less(outer, inner),
            "These radii are measured from a coordinate axis, not from the line.",
            AXIS,
        ),
        (
            _squared_gap(outer, inner),
            "The radii were subtracted before squaring, so the axis dropped out.",
            HOLE,
        ),
        *([(_less(near, far), EXCHANGED, HOLE)] if rng.random() < 0.5 else []),
        (_squared(far), NO_HOLE, HOLE),
        (rf"\left({_squared(far)} + {_squared(near)}\right)", HOLE_ADDED, HOLE),
    ]
    return -p, _less(far, near), pool


def _axis_beyond(rng: Random, near: str, far: str, size: int) -> tuple:
    """A line at q on the far side of the region: ``near`` is the graph nearer to the line,
    ``far`` the one farther off."""
    q = size + rng.randint(0, 3)
    outer, inner = f"{q} - {_plain(far)}", f"{q} - {_plain(near)}"
    plus_far, plus_near = f"{q} + {far}", f"{q} + {near}"
    added = rf"The distance to the line at {q} is {q} less the coordinate, not their sum."
    pool = [
        *([(_less(inner, outer), EXCHANGED, HOLE)] if rng.random() < 0.5 else []),
        (_squared(outer), NO_HOLE, HOLE),
        (rf"\left({_squared(outer)} + {_squared(inner)}\right)", HOLE_ADDED, HOLE),
        (_less(plus_far, plus_near), added, AXIS),
        (
            _less(plus_near, plus_far),
            rf"The distances were added to {q}, and the graph nearer to the axis was taken as "
            "the outer one.",
            AXIS,
        ),
        (
            _less(near, far),
            "These radii are measured from a coordinate axis, not from the line.",
            AXIS,
        ),
        (
            _squared_gap(near, far),
            "The radii were subtracted before squaring, so the axis dropped out.",
            HOLE,
        ),
        (_less(outer, near), "Only one radius was measured from the line.", AXIS),
    ]
    return q, _less(outer, inner), pool


def _bare(side: str) -> str:
    """A radius as ``_squared`` printed it, without its bracket."""
    return side[len(r"\left(") : -len(r"\right)")] if side.startswith(r"\left(") else side


def _shifted(
    rng: Random,
    r: Region,
    name: str,
    axis: int,
    body: str,
    pool: list,
    low: int,
    high: int,
    var: str,
    why: str,
) -> Draft:
    key = _integral(low, high, body, var)
    rows = [(_integral(low, high, other, var), note, trap) for other, note, trap in pool]
    radii = re.fullmatch(r"\\left\((.*)\^\{2\} - (.*)\^\{2\}\\right\)", body)
    rows.append(_squared_after(low, high, *(_bare(side) for side in radii.groups()), var))
    return _which(
        rng,
        _revolved(r.words, _line(name, axis)),
        key,
        "Each radius is the distance from the axis to a graph.",
        rows,
        [*work(why, key)],
        f"shift {name} {r.name} {axis}",
    )


def _which_shift_y(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS, _small)
    if rng.random() < 0.5:
        axis, body, pool = _axis_below(rng, r.top.tex, r.bottom.tex)
    else:
        if r.d > 9:
            raise Reject("a far line")
        axis, body, pool = _axis_beyond(rng, r.top.tex, r.bottom.tex, r.d)
    side = "below" if axis < 0 else "above"
    why = (
        rf"The line is {side} the region. The outer radius reaches the graph farther from it and "
        "the inner radius the nearer one."
    )
    return _shifted(rng, r, "y", axis, body, pool, r.a, r.b, "x", why)


def _which_shift_x(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS, _small)
    if rng.random() < 0.5:
        axis, body, pool = _axis_below(rng, r.right.tex, r.left.tex)
    else:
        if r.b > 9:
            raise Reject("a far line")
        axis, body, pool = _axis_beyond(rng, r.right.tex, r.left.tex, r.b)
    side = "left" if axis < 0 else "right"
    why = (
        rf"Cut across the axis, so integrate in y. The line is {side} of the region; the outer "
        "radius reaches the graph farther from it."
    )
    return _shifted(rng, r, "x", axis, body, pool, r.c, r.d, "y", why)


# -- t2: the volume ------------------------------------------------------------


def _pi(value: Fraction) -> str:
    return mathwrite.term(value, PI)


def _valued(
    rng: Random,
    stem: str,
    key: Fraction,
    mistakes: list,
    words: str,
    setup: str,
    identity: str,
) -> Draft:
    """The volume in units of pi as a choice; slips ``(value, feedback, trap)`` that are not
    positive are left out."""
    if key.denominator > 420 or key > 5000:
        raise Reject("an awkward volume")
    rows = [
        (_pi(value), feedback, trap)
        for value, feedback, trap in mistakes
        if value > 0 and value != key and value.denominator <= 420
    ]
    return chosen(
        rng,
        [stem, HOW_MUCH],
        _pi(key),
        rows,
        "This adds up the areas of the cross sections of the solid.",
        work(words, f"{setup} = {_pi(key)}"),
        identity,
    )


def _value_disk_x(rng: Random) -> Draft:
    kind = rng.choice(("square", "root", "line", "cube"))
    if kind == "square":
        c, b = rng.randint(1, 4), rng.choice((1, 2, 3))
        top = _graph(rf"x^{{2}} + {c}", (2, 1), (0, c))
    elif kind == "root":
        k, b = rng.randint(1, 4), rng.randint(2, 6)
        top = _graph(mathwrite.term(k, r"\sqrt{x}"), (Fraction(1, 2), k))
    elif kind == "line":
        m, c, b = rng.randint(1, 3), rng.randint(1, 4), rng.choice((1, 2, 3))
        top = _graph(mathwrite.linear(m, c), (1, m), (0, c))
    else:
        k, b = rng.randint(1, 4), rng.choice((1, 2))
        top = _graph(mathwrite.term(k, "x^{3}"), (3, k))
    a = 0
    if kind in ("square", "line"):
        words = (
            rf"Let \(R\) be the region bounded by the graph of \(y = {top.tex}\), the "
            rf"\(x\)-axis, and the lines \(x = 0\) and \(x = {b}\)."
        )
    else:
        words = (
            rf"Let \(R\) be the region bounded by the graph of \(y = {top.tex}\), the "
            rf"\(x\)-axis, and the line \(x = {b}\)."
        )
    square = _times(top.terms, top.terms)
    key = _exact(square, a, b)
    height = _plain_value(top.terms, b)
    mistakes = [
        (_exact(top.terms, a, b), "The radius was not squared.", SQUARE),
        (2 * _exact(top.terms, a, b), r"This uses \(2\pi r\), a circumference.", SQUARE),
        (height**2 * b, "This is a cylinder with the radius at the right end.", None),
        (
            _exact(top.terms, a, b) ** 2,
            r"The integral was squared. Square the radius inside the integral.",
            SQUARE,
        ),
    ]
    raised = sum((c * _at(b, p + 1) for p, c in square.items()), Fraction(0))
    mistakes += [
        (raised, "The powers were raised without dividing by the new exponent.", None),
        (4 * key, "The diameter was used where the radius belongs.", SQUARE),
        (
            _exact(top.terms, a, b) ** 2 / b,
            "This is a cylinder whose radius is the average height. Square before integrating.",
            SQUARE,
        ),
    ]
    if len(top.terms) > 1:
        separate = {2 * p: c * c for p, c in top.terms.items()}
        mistakes.append(
            (
                _exact(separate, a, b),
                "The middle term of the squared radius is missing.",
                SQUARE,
            )
        )
    return _valued(
        rng,
        _revolved(words, X_AXIS),
        key,
        mistakes,
        "Disks across the x-axis, with the height of the graph as radius.",
        _integral(a, b, _squared(top.tex)),
        f"disk x value {top.tex} {b}",
    )


def _plain_value(terms: dict, x) -> Fraction:
    return sum((c * _at(x, p) for p, c in terms.items()), Fraction(0))


def _value_disk_y(rng: Random) -> Draft:
    bound, inverse, h, end, words = _cap(rng)
    square = _times(inverse.terms, inverse.terms)
    key = _exact(square, 0, h)
    mistakes = [
        (_safe(inverse.terms, 0, h), "The radius was not squared.", SQUARE),
        (
            _safe(_times(bound.terms, bound.terms), 0, end),
            r"This turns the area under the graph about the x-axis.",
            VARIABLE,
        ),
        (Fraction(end * end * h), "This is the cylinder around the solid.", None),
        (
            _safe(_rings(_number(h), bound), 0, end),
            r"This turns \(R\) about the x-axis instead.",
            VARIABLE,
        ),
        (end * end * h - key, r"This is the part of the cylinder outside the solid.", None),
        (2 * _safe(inverse.terms, 0, h), r"This uses \(2\pi r\), a circumference.", SQUARE),
    ]
    return _valued(
        rng,
        _revolved(words, Y_AXIS),
        key,
        mistakes,
        rf"Disks across the y-axis, with radius \(x = {inverse.tex}\).",
        _integral(0, h, _squared(inverse.tex), "y"),
        f"disk y value {bound.tex} {h}",
    )


def _safe(terms: dict, low, high) -> Fraction:
    """The integral, or -1 where it is irrational, which no option shows."""
    try:
        return _exact(terms, low, high)
    except Reject:
        return Fraction(-1)


def _washer_slips(outer: Graph, inner: Graph, low: int, high: int, axis_word: str) -> list:
    difference = _plus((outer.terms, 1), (inner.terms, -1))
    return [
        (
            _safe(_times(difference, difference), low, high),
            "The radii were subtracted before squaring. Square each, then subtract.",
            HOLE,
        ),
        (
            _safe(_times(outer.terms, outer.terms), low, high),
            "This is the solid without its hole.",
            HOLE,
        ),
        (
            _safe(difference, low, high),
            rf"This is \(\pi\) times the area of \(R\). The radii about the {axis_word} must be "
            "squared.",
            SQUARE,
        ),
        (
            _safe(
                _plus((_times(outer.terms, outer.terms), 1), (_times(inner.terms, inner.terms), 1)),
                low,
                high,
            ),
            "The hole was added. It has to be taken away.",
            HOLE,
        ),
    ]


def _more_slips(outer: Graph, inner: Graph, low: int, high: int, axis: int = 0) -> list:
    """Further slips for radii measured from a line at ``axis``."""
    shift = ({Fraction(0): Fraction(axis)}, -1)
    far = _plus((outer.terms, 1), shift)
    near = _plus((inner.terms, 1), shift)
    difference = _plus((outer.terms, 1), (inner.terms, -1))
    reach = max(abs(_plain_value(far, low)), abs(_plain_value(far, high)))
    around = reach**2 * (high - low)
    key = _exact(_rings(outer, inner, axis), low, high)
    hole = _safe(_times(near, near), low, high)
    return [
        (hole, "This is the hole alone.", HOLE),
        (around, "This is a cylinder around the whole solid.", None),
        (around - key, "This is the part of that cylinder outside the solid.", None),
        (
            2 * _safe(difference, low, high),
            r"This uses \(2\pi r\), a circumference. A disk's area is \(\pi r^{2}\).",
            SQUARE,
        ),
    ]


def _value_washer_x(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS + _ABOUT_X, _small)
    key = _exact(_rings(r.top, r.bottom), r.a, r.b)
    mistakes = _washer_slips(r.top, r.bottom, r.a, r.b, "x-axis")
    mistakes += _more_slips(r.top, r.bottom, r.a, r.b)
    if r.d:
        mistakes.append(
            (
                _safe(_rings(r.right, r.left), r.c, r.d),
                "This is the volume about the y-axis.",
                VARIABLE,
            )
        )
    return _valued(
        rng,
        _revolved(r.words, X_AXIS),
        key,
        mistakes,
        rf"Cut across the x-axis, for x from {r.a} to {r.b}. Each cut is a washer.",
        _integral(r.a, r.b, _less(r.top.tex, r.bottom.tex)),
        f"washer x value {r.name}",
    )


def _value_washer_y(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS, _small)
    key = _exact(_rings(r.right, r.left), r.c, r.d)
    mistakes = _washer_slips(r.right, r.left, r.c, r.d, "y-axis")
    mistakes += _more_slips(r.right, r.left, r.c, r.d)
    mistakes.append(
        (
            _safe(_rings(r.top, r.bottom), r.a, r.b),
            "This is the volume about the x-axis.",
            VARIABLE,
        )
    )
    return _valued(
        rng,
        _revolved(r.words, Y_AXIS),
        key,
        mistakes,
        rf"Cut across the y-axis, for y from {r.c} to {r.d}. Each cut is a washer.",
        _integral(r.c, r.d, _less(r.right.tex, r.left.tex), "y"),
        f"washer y value {r.name}",
    )


def _shift_slips(axis: int, outer: Graph, inner: Graph, low: int, high: int, around: str) -> list:
    """Slips when the line is at ``axis`` and ``outer`` is the graph farther from it."""
    difference = _plus((outer.terms, 1), (inner.terms, -1))
    shifted = _plus((outer.terms, 1), ({Fraction(0): Fraction(axis)}, -1))
    return [
        (
            abs(_safe(_rings(outer, inner), low, high)),
            rf"This turns \(R\) about the {around}. The radii start at the line.",
            AXIS,
        ),
        (
            abs(_safe(_rings(outer, inner, -axis), low, high)),
            rf"The distance to the line was found with the wrong sign: {abs(axis)} was "
            + ("subtracted." if axis < 0 else "added."),
            AXIS,
        ),
        (
            _safe(_times(difference, difference), low, high),
            "The radii were subtracted before squaring, so the axis dropped out.",
            HOLE,
        ),
        (
            _safe(
                _plus((_times(shifted, shifted), 1), (_times(inner.terms, inner.terms), -1)),
                low,
                high,
            ),
            "Only the outer radius was measured from the line.",
            AXIS,
        ),
        (
            _safe(_times(shifted, shifted), low, high),
            "This is the solid without its hole.",
            HOLE,
        ),
    ]


def _value_shift(rng: Random, vertical: bool) -> Draft:
    r = _between(rng, _BOTH_WAYS, _small)
    if vertical:
        first, second, low, high, size, name, var = r.right, r.left, r.c, r.d, r.b, "x", "y"
        around = "y-axis"
    else:
        first, second, low, high, size, name, var = r.top, r.bottom, r.a, r.b, r.d, "y", "x"
        around = "x-axis"
    if size > 9:
        raise Reject("a far line")
    if rng.random() < 0.5:
        axis = -rng.randint(1, 3)
        outer, inner = first, second
        radii = (f"{outer.tex} + {-axis}", f"{inner.tex} + {-axis}")
    else:
        axis = size + rng.randint(0, 2)
        outer, inner = second, first
        radii = (f"{axis} - {outer.tex}", f"{axis} - {inner.tex}")
    key = _exact(_rings(outer, inner, axis), low, high)
    words = (
        r"The axis is not a coordinate axis, so each radius is a distance from the line. "
        r"The graph farther from the line gives the outer radius."
    )
    return _valued(
        rng,
        _revolved(r.words, _line(name, axis)),
        key,
        _shift_slips(axis, outer, inner, low, high, around)
        + _more_slips(outer, inner, low, high, axis),
        words,
        _integral(low, high, _less(*radii), var),
        f"shift {name} value {r.name} {axis}",
    )


def _value_shift_y(rng: Random) -> Draft:
    return _value_shift(rng, False)


def _value_shift_x(rng: Random) -> Draft:
    return _value_shift(rng, True)


_T1 = {
    "easy": (_which_disk_x, _which_disk_y),
    "medium": (_which_washer_x, _which_washer_y),
    "hard": (_which_shift_y, _which_shift_x),
}
_T2 = {
    "easy": (_value_disk_x, _value_disk_y),
    "medium": (_value_washer_x, _value_washer_y),
    "hard": (_value_shift_y, _value_shift_x),
}


def draw_setup(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


def draw_volume(rng: Random, level: str) -> Draft:
    return drawn(_T2[level], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_UNDER = (
    r"Let \\\(R\\\) be the region bounded by the graph of \\\(y = " + _TEX + r"\\\), the "
    r"\\\(x\\\)-axis, and (?:the lines \\\(x = (\d+)\\\) and |the line )\\\(x = (\d+)\\\)\."
)
_ENCLOSED = (
    r"Let \\\(R\\\) be the region (in the first quadrant )?enclosed by the graphs of \\\(y = "
    + _TEX
    + r"\\\) and \\\(y = "
    + _TEX
    + r"\\\)\."
)
_CAP = (
    r"Let \\\(R\\\) be the region in the first quadrant bounded by the graph of \\\(y = "
    + _TEX
    + r"\\\), the line \\\(y = (\d+)\\\), and the \\\(y\\\)-axis\."
)
_AXIS = (
    r" \\\(R\\\) is revolved about the (?:\\\(([xy])\\\)-axis|line \\\(([xy]) = "
    r"(-?\d+)\\\))\."
)


def _function(tex: str):
    expr = mathread.read_expr(tex)
    return lambda x: expr(x=x)


def _whole_points(gap, start: int) -> list[int]:
    """The whole numbers from ``start`` where ``gap`` is zero."""
    found = []
    for n in range(start, 41):
        if abs(gap(mpmath.mpf(n))) < mpmath.mpf("1e-30"):
            found.append(n)
    return found


def _read_region(text: str) -> tuple:
    """(a, b, bottom, top), each side a function of x."""
    if found := re.fullmatch(_UNDER, text):
        top = _function(found[1])
        a, b = int(found[2] or 0), int(found[3])
        if found[2] is None and abs(top(mpmath.mpf(0))) > 0:
            raise ValueError("one line does not close this region")
        return a, b, lambda x: mpmath.mpf(0), top
    if found := re.fullmatch(_CAP, text):
        bound, height = _function(found[1]), mpmath.mpf(found[2])
        (end,) = _whole_points(lambda x: bound(x) - height, 0)
        if not bound(mpmath.mpf(0)) < height:
            raise ValueError("the graph does not start below the line")
        return 0, end, bound, lambda x: height
    found = match(_ENCLOSED, text)
    one, two = _function(found[2]), _function(found[3])
    start = 0 if found[1] else -30
    a, b = _whole_points(lambda x: one(x) - two(x), 0 if "sqrt" in found[2] + found[3] else start)
    middle = mpmath.mpf(a + b) / 2
    low, high = sorted((one, two), key=lambda f: f(middle))
    for i in range(1, 8):
        x = a + (b - a) * mpmath.mpf(i) / 8
        if not high(x) > low(x):
            raise ValueError("the graphs cross inside the region")
    return a, b, low, high


def _volume(stem_text: str) -> mpmath.mpf:
    found = re.search(_AXIS + r"$", stem_text)
    if found is None:
        raise ValueError("no axis")
    a, b, bottom, top = _read_region(stem_text[: found.start()])
    name, line, where = found.groups()
    vertical = (name or line) == ("y" if name else "x")
    at = mpmath.mpf(where or 0)
    samples = [a + (b - a) * mpmath.mpf(i) / 40 for i in range(41)]
    if vertical:
        if a < at < b:
            raise ValueError("the axis crosses the region")

        def ring(x):
            return 2 * mpmath.pi * abs(x - at) * (top(x) - bottom(x))

    else:
        if not (all(at <= bottom(x) for x in samples) or all(at >= top(x) for x in samples)):
            raise ValueError("the axis crosses the region")

        def ring(x):
            middle = (top(x) + bottom(x)) / 2
            return 2 * mpmath.pi * abs(middle - at) * (top(x) - bottom(x))

    return mpmath.quad(ring, [a, b])


def solve(q: Printed) -> list[str]:
    question = plain_text([q.stem[-1]])
    if question not in (WHICH, HOW_MUCH):
        raise ValueError("a question this does not know")
    volume = _volume(plain_text(q.stem[:-1]))
    right = []
    for identifier, content in q.options:
        (tex,) = formulas(content)
        if (question == WHICH) != (r"\int" in tex):
            raise ValueError("an option of another kind")
        if mathread.close(mathread.read_expr(tex)(), volume):
            right.append(identifier)
    return right


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_setup,
        solve,
        est_seconds={"easy": 40, "medium": 70, "hard": 100},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_volume,
        solve,
        est_seconds={"easy": 75, "medium": 110, "hard": 150},
        author=AUTHOR,
    ),
]

# -- machine checks of the hand-written questions ------------------------------


def _paragraphs(q) -> str:
    return plain_text([block for block in q.stem if block["type"] == "paragraph"])


def _pick(q, volume) -> str:
    """The option whose printed value or integral is ``volume``."""
    (found,) = [
        identifier
        for identifier, content in q.options.items()
        if mathread.close(mathread.read_expr(formulas(content)[0])(), volume)
    ]
    return found


def _strips(bottom, top, a, b, axis):
    """The volume about the line y = axis, outside the region, by Pappus strips."""
    return mpmath.quad(
        lambda x: 2 * mpmath.pi * abs((top(x) + bottom(x)) / 2 - axis) * (top(x) - bottom(x)),
        [a, b],
    )


def _zero(x):
    return mpmath.mpf(0)


def _s01(q):
    """The area of the washer: the strip at that x times the path of its middle."""
    text = _paragraphs(q)
    first, second = re.findall(r"\\\(y = " + _TEX + r"\\\)", text)
    one, two = _function(first), _function(second)
    x = mpmath.mpf(match(r"(?s).*at \\\(x = (\d+)\\\) has area .*What is \\\(k\\\)\?", text)[1])
    low, high = sorted((one(x), two(x)))
    if low < 0 or "about the \\(x\\)-axis" not in text:
        raise ValueError("not a washer about the x-axis")
    return int(mpmath.nint((low + high) * (high - low)))


def _s02(q):
    if "right Riemann sum" not in _paragraphs(q):
        raise ValueError("another sum")
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [(int(h), int(r)) for h, r in table["rows"]]
    total = sum((h - before) * r * r for (before, _), (h, r) in zip(rows, rows[1:]))
    return _pick(q, total * mpmath.pi)


def _s03(q):
    """The dashed line is read from the drawing."""
    text = _paragraphs(q)
    found = match(
        r"The shaded region \\\(R\\\) is bounded by the graph of \\\(y = " + _TEX + r"\\\), "
        r"the \\\(x\\\)-axis, and the line \\\(x = (\d+)\\\)\. \\\(R\\\) is revolved about the "
        r"dashed line\.\s+Which integral gives the volume of the solid\?",
        text,
    )
    svg = (CONTENT / SKILL / "figures/root-region.svg").read_text(encoding="utf-8")
    frame = {
        name: float(re.search(rf'data-{name}="([-\d.]+)"', svg)[1])
        for name in ("ymax", "top", "scale")
    }
    drawn_at = float(re.search(r'class="revolution-axis"[^>]*y1="([\d.]+)"', svg)[1])
    axis = round(frame["ymax"] - (drawn_at - frame["top"]) / frame["scale"], 3)
    return _pick(q, _strips(_zero, _function(found[1]), 0, int(found[2]), axis))


def _s05(q):
    found = match(
        r"The region bounded by the graph of \\\(y = " + _TEX + r"\\\), the \\\(x\\\)-axis, "
        r"and the lines \\\(x = (\d+)\\\) and \\\(x = (\d+)\\\) is revolved about the "
        r"\\\(x\\\)-axis\. The plane \\\(x = h\\\) divides the solid into two parts of equal "
        r"volume\.\s+What is \\\(h\\\)\?",
        _paragraphs(q),
    )
    top, a, b = _function(found[1]), int(found[2]), int(found[3])
    half = _strips(_zero, top, a, b, 0) / 2
    h = mpmath.findroot(lambda h: _strips(_zero, top, a, h, 0) - half, (a, b), solver="illinois")
    return float(h)


def _s06(q):
    text = _paragraphs(q)
    found = match(r"(?s).*the volume of the solid is \\\((.*?)\\\)\.\s+What is \\\(k\\\)\?", text)
    if r"\(y = kx\) and \(y = x^{2}\) is revolved about the \(x\)-axis" not in text:
        raise ValueError("another region")
    volume = mathread.read_expr(found[1])()

    def excess(k):
        return _strips(lambda x: x * x, lambda x: k * x, 0, k, 0) - volume

    return float(mpmath.findroot(excess, (mpmath.mpf("0.5"), 10), solver="illinois"))


CHECKS = {"s01": _s01, "s02": _s02, "s03": _s03, "s05": _s05, "s06": _s06}
