r"""Variants for Calculus BC, ``bc-u8-volume-revolution``.

The stem states the region by its bounding graphs and lines and names the axis. ``t1`` asks which
integral gives the volume, ``t2`` for the volume. Easy is disks about the x-axis or the y-axis,
medium washers about an axis or about a line along the region's far corner, hard a line
y = k or x = k past the region. The four integrals of ``t1`` are the volumes of four solids of one
drawing, and the stem asks for each of them equally often.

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
from dataclasses import dataclass, replace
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
from apcy.trainer.templates.bc._shared import PI, drawn, match, terminates, typed, unprinted, work
from apcy.trainer.templates.bc._u5_u8 import CONTENT, asked, drawn_curve, when_asked
from apcy.trainer.templates.bc._u5_u8_draw import exact_decimal
from apcy.trainer.templates.bc._u5_u8_read import function, settled

SKILL = "bc-u8-volume-revolution"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SQUARE = "radius-not-squared"
HOLE = "washer-difference"
AXIS = "radius-from-axis"
VARIABLE = "wrong-variable"

WHICH = "Which integral gives the volume of the solid?"
HOW_MUCH = r"The volume of the solid is \(k\pi\). What is \(k\)?"
PLACES = " Give a fraction or a decimal to three places."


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


def _rooted(tex: str, order: int, coefficient: int, over: int = 1) -> Graph:
    """``x = (coefficient / over * y)^(1/order)``, with terms only where the root of the
    coefficient is rational; a region without them is not used for a value about the y-axis."""
    top, bottom = round(coefficient ** (1 / order)), round(over ** (1 / order))
    if top**order != coefficient or bottom**order != over:
        return Graph(tex, None)
    return _graph(tex, (Fraction(1, order), Fraction(top, bottom)))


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


def _flat_parabola(rng: Random, m: int, b: int) -> Region:
    """y = x/m over y = x^2/(mb), mb a square: the x-values pass the y-values."""
    top = _graph(rf"\frac{{x}}{{{m}}}", (1, Fraction(1, m)))
    bottom = _graph(rf"\frac{{x^{{2}}}}{{{m * b}}}", (2, Fraction(1, m * b)))
    half = _root(m * b, 2)
    right = _graph(mathwrite.term(half, r"\sqrt{y}"), (Fraction(1, 2), half))
    left = _graph(mathwrite.term(m, "y"), (1, m))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, b, right, left, 0, b // m, f"flat {m} {b}")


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
    *((_flat_parabola, m, b) for m, b in ((2, 2), (2, 8), (3, 3), (4, 4))),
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


def _plain(tex: str) -> str:
    """A side as an integrand of its own."""
    summed = " + " in tex or " - " in tex or tex.startswith("-")
    return rf"\left({tex}\right)" if summed else tex


def _revolved(region_words: str, axis: str) -> str:
    return rf"{region_words} \(R\) is revolved about {axis}."


X_AXIS = r"the \(x\)-axis"
Y_AXIS = r"the \(y\)-axis"


def _line(name: str, value: int) -> str:
    return rf"the line \({name} = {value}\)"


# -- t1: which integral --------------------------------------------------------
#
# The four options are the volumes of four solids, all built from the numbers of the question,
# each with limits that fit its variable. The stem asks for each of them equally often, so the
# options alone say nothing.


def _four(
    rng: Random, stem: str, options: dict, asked: str, why: str, explanation: list, identity: str
) -> Draft:
    """``options`` maps a name to ``(tex, what that integral is, trap)``; ``asked`` is the key."""
    values = [mathread.read_expr(tex)() for tex, _, _ in options.values()]
    if any(mathread.close(x, y) for x, y in itertools.combinations(values, 2)):
        raise Reject("two options of one value")
    return Draft(
        stem=[paragraph(stem), paragraph(WHICH)],
        answer=distract.choices(
            options[asked][0],
            [row for name, row in options.items() if name != asked],
            why=why,
            show=math,
        ),
        explanation=explanation,
        identity=identity,
    )


def _disk(rng: Random, bound: Graph, inverse: Graph, h: int, end: int, form: str) -> Draft:
    """A graph through the origin, up to (end, h). The solids are the region under it and the
    region left of it, each turned about each axis."""
    asked = rng.choice((("under", "x"), ("under", "y"), ("left", "y"), ("left", "x")))
    solids = {
        ("under", "x"): _integral(0, end, _squared(bound.tex)),
        ("under", "y"): _integral(0, h, _less(str(end), inverse.tex), "y"),
        ("left", "y"): _integral(0, h, _squared(inverse.tex), "y"),
        ("left", "x"): _integral(0, end, _less(str(h), bound.tex)),
    }
    washers = (("under", "y"), ("left", "x"))
    named = {"under": "the region under the graph", "left": r"the region beside the \(y\)-axis"}
    options = {
        (part, axis): (
            tex,
            rf"This turns {named[part]} about the \({axis}\)-axis.",
            VARIABLE if axis != asked[1] else HOLE if asked in washers else None,
        )
        for (part, axis), tex in solids.items()
    }
    part, axis = asked
    if part == "under":
        region = (
            rf"Let \(R\) be the region bounded by the graph of \(y = {bound.tex}\), the "
            rf"\(x\)-axis, and the line \(x = {end}\)."
        )
    else:
        region = (
            rf"Let \(R\) be the region in the first quadrant bounded by the graph of "
            rf"\(y = {bound.tex}\), the line \(y = {h}\), and the \(y\)-axis."
        )
    why, steps = {
        ("under", "x"): (
            "Cut across the x-axis: each disk has the height of the graph as its radius.",
            rf"Disks across the x-axis, with radius \(y = {bound.tex}\), for x from 0 to {end}.",
        ),
        ("under", "y"): (
            "Cut across the y-axis: each washer runs from the graph out to the line at the side.",
            rf"For y from 0 to {h}, the outer radius is {end} and the inner radius "
            rf"\(x = {inverse.tex}\).",
        ),
        ("left", "y"): (
            "Cut across the y-axis: each disk has radius x, written in terms of y.",
            rf"Disks across the y-axis, with radius \(x = {inverse.tex}\), for y from 0 to {h}.",
        ),
        ("left", "x"): (
            "Cut across the x-axis: each washer runs from the graph up to the line on top.",
            rf"For x from 0 to {end}, the outer radius is {h} and the inner radius "
            rf"\(y = {bound.tex}\).",
        ),
    }[asked]
    return _four(
        rng,
        _revolved(region, X_AXIS if axis == "x" else Y_AXIS),
        options,
        asked,
        why,
        [*work(steps, options[asked][0])],
        f"disk {part} {axis} {form}",
    )


# A graph through the origin of a square or a square root is left out: the solids it sweeps come
# in halves of one cylinder, so two of the four integrals would have one value.

# x^n over a number, up to a whole height below ``end``: (n, the number, end)
_SHALLOW = ((3, 8, 2), (3, 27, 3), (3, 32, 4), (3, 64, 4), (4, 16, 2), (4, 27, 3), (4, 81, 3))


def _disk_power(rng: Random) -> Draft:
    """A third or fourth power of x, whose height passes its width in half the draws."""
    if rng.random() < 0.5:
        k, n = rng.choice((1, 2, 3)), rng.choice((3, 3, 4))
        end = rng.randint(2, 3 if n == 3 else 2)
        bound = _graph(mathwrite.term(k, f"x^{{{n}}}"), (n, k))
        under, height = "y" if k == 1 else rf"\frac{{y}}{{{k}}}", k * end**n
    else:
        n, p, end = rng.choice(_SHALLOW)
        bound = _graph(rf"\frac{{x^{{{n}}}}}{{{p}}}", (n, Fraction(1, p)))
        under, height = f"{p}y", end**n // p
    inverse = _graph(rf"\sqrt[{n}]{{{under}}}", (Fraction(1, n), 1))
    # a number in front only scales the solid, so it is not part of the question's identity
    return _disk(rng, bound, inverse, height, end, f"power {n} {end}")


# k times the cube root of x up to x = root^3: (k, root), higher than wide and then wider than high
_CUBE_ROOT_TALL = ((2, 1), (3, 1), (4, 1), (5, 2), (6, 2))
_CUBE_ROOT_WIDE = ((1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (4, 3))


def _disk_flat(rng: Random) -> Draft:
    """A line or a cube root, higher than it is wide in half the draws."""
    tall = rng.random() < 0.5
    if rng.random() < 0.5:
        k, root = rng.choice(_CUBE_ROOT_TALL if tall else _CUBE_ROOT_WIDE)
        bound = _graph(mathwrite.term(k, r"\sqrt[3]{x}"), (Fraction(1, 3), k))
        inverse = _graph("y^{3}" if k == 1 else rf"\frac{{y^{{3}}}}{{{k**3}}}", (3, 1))
        return _disk(rng, bound, inverse, k * root, root**3, f"cube root {root}")
    k, j = rng.choice((2, 3, 4, 5)), rng.randint(1, 3)
    if tall:
        bound = _graph(mathwrite.term(k, "x"), (1, k))
        inverse = _graph(rf"\frac{{y}}{{{k}}}", (1, Fraction(1, k)))
        return _disk(rng, bound, inverse, k * j, j, f"line {j}")
    bound = _graph(rf"\frac{{x}}{{{k}}}", (1, Fraction(1, k)))
    inverse = _graph(mathwrite.term(k, "y"), (1, k))
    return _disk(rng, bound, inverse, j, k * j, f"wide line {k * j} {j}")


def _about(r: Region, name: str, at: int) -> str:
    """The integral for ``r`` turned about the line ``name`` = ``at``, which the region does not
    cross: ``name`` y is a level line, x an upright one, and 0 an axis."""
    if name == "y":
        sides, low, high, var = (r.top.tex, r.bottom.tex), r.a, r.b, "x"
    else:
        sides, low, high, var = (r.right.tex, r.left.tex), r.c, r.d, "y"
    far, near = sides
    if at == 0:
        body = _less(far, near)
    elif at < 0:
        body = _less(f"{far} + {-at}", f"{near} + {-at}")
    else:
        body = _less(f"{at} - {_plain(near)}", f"{at} - {_plain(far)}")
    return _integral(low, high, body, var)


def _axis_words(name: str, at: int) -> str:
    if at == 0:
        return X_AXIS if name == "y" else Y_AXIS
    return _line(name, at)


def _washer(rng: Random, r: Region) -> Draft:
    """A region between two graphs, about an axis or about the line through its far corner."""
    lines = (("y", 0), ("y", r.d), ("x", 0), ("x", r.b))
    asked = rng.choice(lines)
    options = {
        (name, at): (
            _about(r, name, at),
            rf"This is the integral for {_axis_words(name, at)}.",
            AXIS if name == asked[0] else VARIABLE,
        )
        for name, at in lines
    }
    name, at = asked
    top, bottom, right, left = r.top.tex, r.bottom.tex, r.right.tex, r.left.tex
    steps = {
        ("y", True): (
            rf"For x from {r.a} to {r.b}, \(y = {top}\) is farther from the x-axis than "
            rf"\(y = {bottom}\)."
        ),
        ("y", False): (
            rf"No point of the region is above \(y = {at}\), so the lower graph "
            rf"\(y = {bottom}\) is farther from that line and gives the outer radius."
        ),
        ("x", True): (
            rf"For y from {r.c} to {r.d}, the outer radius is \(x = {right}\) and the inner "
            rf"radius \(x = {left}\)."
        ),
        ("x", False): (
            rf"No point of the region is right of \(x = {at}\), so the left graph "
            rf"\(x = {left}\) is farther from that line and gives the outer radius."
        ),
    }[name, at == 0]
    return _four(
        rng,
        _revolved(r.words, _axis_words(name, at)),
        options,
        asked,
        "Each radius is the distance from the axis of revolution to a graph, and the cuts are "
        "across it.",
        [*work(steps, options[asked][0])],
        f"washer {name} {at} {r.name}",
    )


# Each list is drawn from in half the draws of its form: y-values past x-values, then the reverse.
_PARABOLA_TALL = (
    *((_line_parabola, m, p) for m in (2, 3, 4) for p in (1, 4, 9)),
    *((_cubic_line, k) for k in (2, 3)),
)
_PARABOLA_WIDE = tuple(
    (_flat_parabola, m, b)
    for m, b in ((2, 2), (2, 8), (3, 3), (3, 12), (4, 4), (4, 16), (2, 18), (5, 5))
)
_ROOT_TALL = tuple((_root_over, r, m) for r in (2, 3, 4) for m in (2, 3, 4))
_ROOT_WIDE = tuple((_line_root, k) for k in (2, 3, 4, 5, 6, 7, 8))


def _cubic_under_line(rng: Random, m: int, p: int) -> Region:
    """y = mx over y = x^3/p in the first quadrant, mp a square."""
    end = _root(m * p, 2)
    top = _graph(mathwrite.term(m, "x"), (1, m))
    bottom = _graph("x^{3}" if p == 1 else rf"\frac{{x^{{3}}}}{{{p}}}", (3, Fraction(1, p)))
    right = _rooted(r"\sqrt[3]{y}" if p == 1 else rf"\sqrt[3]{{{p}y}}", 3, p)
    left = _graph("y" if m == 1 else rf"\frac{{y}}{{{m}}}", (1, Fraction(1, m)))
    words = _enclosed(rng, top, bottom, True)
    return Region(words, top, bottom, 0, end, right, left, 0, m * end, f"cubic {m} {p}")


def _cubic_under_square(rng: Random, k: int) -> Region:
    """y = kx^2 over y = x^3."""
    top = _graph(mathwrite.term(k, "x^{2}"), (2, k))
    bottom = _graph("x^{3}", (3, 1))
    right = _graph(r"\sqrt[3]{y}", (Fraction(1, 3), 1))
    left = _rooted(r"\sqrt{y}" if k == 1 else rf"\sqrt{{\frac{{y}}{{{k}}}}}", 2, 1, k)
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, k, right, left, 0, k**3, f"square {k}")


def _root_over_square(rng: Random, a: int, b: int) -> Region:
    """y = b sqrt(x) over y = x^2/a, ab a cube."""
    t = _root(a * b, 3)
    top = _graph(mathwrite.term(b, r"\sqrt{x}"), (Fraction(1, 2), b))
    bottom = _graph("x^{2}" if a == 1 else rf"\frac{{x^{{2}}}}{{{a}}}", (2, Fraction(1, a)))
    right = _rooted(r"\sqrt{y}" if a == 1 else rf"\sqrt{{{a}y}}", 2, a)
    left = _graph("y^{2}" if b == 1 else rf"\frac{{y^{{2}}}}{{{b * b}}}", (2, Fraction(1, b * b)))
    words = _enclosed(rng, top, bottom, False)
    return Region(words, top, bottom, 0, t * t, right, left, 0, b * t, f"rootsquare {a} {b}")


# Regions that no line halves: about the four lines of ``_washer`` their volumes differ.
_CUBICS = (
    *(
        (_cubic_under_line, m, p)
        for m, p in ((1, 4), (4, 1), (1, 9), (9, 1), (2, 2), (3, 3), (2, 8), (4, 4), (1, 16))
    ),
    *((_cubic_under_square, k) for k in (1, 2, 3)),
)
_ROOT_SQUARES = tuple(
    (_root_over_square, a, b)
    for a, b in ((1, 1), (8, 1), (4, 2), (2, 4), (1, 8), (27, 1), (9, 3), (3, 9), (1, 27))
)


# Those whose x in terms of y has rational coefficients, for a value about the y-axis.
_CURVES_IN_Y = (
    *((_cubic_under_line, m, p) for m, p in ((4, 1), (2, 8), (1, 64))),
    *((_cubic_under_square, k) for k in (1,)),
    *((_root_over_square, a, b) for a, b in ((1, 1), (4, 2), (9, 3))),
    (_flat_parabola, 5, 5),
)


def _washer_cubic(rng: Random) -> Draft:
    return _washer(rng, _between(rng, _CUBICS))


def _washer_root(rng: Random) -> Draft:
    return _washer(rng, _between(rng, _ROOT_SQUARES))


def _moved(rng: Random, r: Region) -> Draft:
    """A region between two graphs about a line y = k or x = k. The four options are the
    volumes about y = k, y = -k, x = k and x = -k, and ``k`` is past the region."""
    k = max(r.b, r.d) + rng.randint(1, 3)
    asked = rng.choice((("y", k), ("y", -k), ("x", k), ("x", -k)))

    options = {}
    for name, at in (("y", k), ("y", -k), ("x", k), ("x", -k)):
        other = asked[1] == -at and asked[0] == name
        options[name, at] = (
            _about(r, name, at),
            rf"This is the integral for the line \({name} = {at}\).",
            AXIS if other else VARIABLE,
        )
    name, at = asked
    side = {("y", True): "below", ("y", False): "above", ("x", True): "left of"}.get(
        (name, at < 0), "right of"
    )
    var = "x" if name == "y" else "y"
    steps = (
        rf"The line is {side} the region, so integrate in {var}. The outer radius is the distance "
        "from the line to the graph farther from it."
    )
    return _four(
        rng,
        _revolved(r.words, _line(name, at)),
        options,
        asked,
        "Each radius is the distance from this line to a graph, and the cuts are across it.",
        [*work(steps, options[asked][0])],
        f"moved {name} {'below' if at < 0 else 'above'} {r.name}",
    )


def _named(region: Region) -> bool:
    """A region for a question that only names an integral: its numbers are not worked with."""
    return max(region.b, region.d) <= 27


def _moved_power(rng: Random) -> Draft:
    return _moved(rng, _between(rng, _PARABOLA_TALL + _PARABOLA_WIDE, _named))


def _moved_root(rng: Random) -> Draft:
    return _moved(rng, _between(rng, _ROOT_TALL + _ROOT_WIDE, _named))


# -- t2: the volume ------------------------------------------------------------


def _pi(value: Fraction) -> str:
    return mathwrite.term(value, PI)


def _valued(
    stem: str, key: Fraction, mistakes: list, words: str, setup: str, identity: str
) -> Draft:
    """The volume in units of pi, typed. The near values are the slips ``(value, feedback, trap)``
    that come out positive."""
    if key.denominator > 420 or key > 5000:
        raise Reject("an awkward volume")
    rows = [
        (value, feedback, trap)
        for value, feedback, trap in mistakes
        if value > 0 and value != key and value.denominator <= 420
    ]
    ends = terminates(key)
    draft = typed(
        [stem, HOW_MUCH if ends else HOW_MUCH + PLACES],
        key,
        rows,
        work(words, f"{setup} = {_pi(key)}"),
        identity=identity,
    )
    if not ends:
        return draft
    return replace(draft, answer=replace(draft.answer, accept=exact_decimal(key)))


def _lazy(terms: dict) -> dict:
    """The square as a student writes it who squares the powers and not their coefficients."""
    square = _times(terms, terms)
    for power, coefficient in terms.items():
        if power and abs(coefficient) != 1:
            square[2 * power] += abs(coefficient) - coefficient**2
    return square


def _unsquared(value: Fraction, key: Fraction) -> list:
    """The row for that slip, where a graph has a coefficient."""
    if value == key:
        return []
    return [(value, r"A coefficient was not squared: \((2x)^{2} = 4x^{2}\).", SQUARE)]


def _value_disk_x(rng: Random) -> Draft:
    kind = rng.choice(("square", "root", "line", "cube"))
    if kind == "square":
        c, b = rng.randint(1, 4), rng.choice((1, 2, 3))
        top = _graph(rf"x^{{2}} + {c}", (2, 1), (0, c))
        form = f"square {c}"
    elif kind == "root":
        k, b = rng.randint(1, 4), rng.randint(2, 6)
        top = _graph(mathwrite.term(k, r"\sqrt{x}"), (Fraction(1, 2), k))
        form = "root"
    elif kind == "line":
        m, c, b = rng.randint(1, 3), rng.randint(1, 4), rng.choice((1, 2, 3))
        top = _graph(mathwrite.linear(m, c), (1, m), (0, c))
        form = f"line {Fraction(c, m)}"
    else:
        k, b = rng.randint(1, 4), rng.choice((1, 2))
        top = _graph(mathwrite.term(k, "x^{3}"), (3, k))
        form = "cube"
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
    mistakes = [
        (_exact(top.terms, a, b), "The radius was not squared.", SQUARE),
        *_unsquared(_exact(_lazy(top.terms), a, b), key),
        (
            _exact(top.terms, a, b) ** 2,
            r"The integral was squared. Square the radius inside the integral.",
            SQUARE,
        ),
    ]
    raised = sum((c * _at(b, p + 1) for p, c in square.items()), Fraction(0))
    mistakes += [
        (raised, "The powers were raised without dividing by the new exponent.", None),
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
        _revolved(words, X_AXIS),
        key,
        mistakes,
        "Disks across the x-axis, with the height of the graph as radius.",
        _integral(a, b, _squared(top.tex)),
        f"disk x value {form} {b}",
    )


def _plain_value(terms: dict, x) -> Fraction:
    return sum((c * _at(x, p) for p, c in terms.items()), Fraction(0))


def _cap(rng: Random) -> tuple:
    """The region left of a rising graph: (graph, its inverse, height, end, words, identity)."""
    kind = rng.choice(("square", "cube", "root", "line"))
    if kind == "square":
        h = rng.choice((4, 9, 16, 25, 36))
        bound = _graph("x^{2}", (2, 1))
        inverse = _graph(r"\sqrt{y}", (Fraction(1, 2), 1))
        end = _root(h, 2)
    elif kind == "cube":
        h = rng.choice((1, 8, 27, 64))
        bound = _graph("x^{3}", (3, 1))
        inverse = _graph(r"\sqrt[3]{y}", (Fraction(1, 3), 1))
        end = _root(h, 3)
    elif kind == "root":
        h = rng.choice((2, 3, 4, 5, 6, 7))
        bound = _graph(r"\sqrt{x}", (Fraction(1, 2), 1))
        inverse = _graph("y^{2}", (2, 1))
        end = h * h
    else:
        k = rng.choice((2, 3, 4))
        end = rng.randint(1, 6)
        h = k * end
        bound = _graph(mathwrite.term(k, "x"), (1, k))
        inverse = _graph(rf"\frac{{y}}{{{k}}}", (1, Fraction(1, k)))
    words = (
        rf"Let \(R\) be the region in the first quadrant bounded by the graph of "
        rf"\(y = {bound.tex}\), the line \(y = {h}\), and the \(y\)-axis."
    )
    # a line's slope only scales the solid, so lines are told apart by their right end alone
    form = f"line {end}" if kind == "line" else f"{bound.tex} {h}"
    return bound, inverse, h, end, words, form


def _value_disk_y(rng: Random) -> Draft:
    bound, inverse, h, end, words, form = _cap(rng)
    square = _times(inverse.terms, inverse.terms)
    key = _exact(square, 0, h)
    about_x = _safe(_rings(_number(h), bound), 0, end)
    under_about_x = _safe(_times(bound.terms, bound.terms), 0, end)
    mistakes = [
        (_safe(inverse.terms, 0, h), "The radius was not squared.", SQUARE),
        *_unsquared(_safe(_lazy(inverse.terms), 0, h), key),
        (
            about_x,
            # under a square root the two solids about the x-axis have the same volume
            r"This is a volume about the x-axis. \(R\) is revolved about the y-axis."
            if about_x == under_about_x
            else r"This turns \(R\) about the x-axis instead.",
            VARIABLE,
        ),
        (under_about_x, r"This turns the area under the graph about the x-axis.", VARIABLE),
        (
            _safe(square, 0, end),
            rf"The limits 0 and {end} are x-values. With \(dy\) the limits are the y-values 0 "
            rf"and {h}.",
            VARIABLE,
        ),
        (
            end * end * h - key,
            r"This turns the region under the graph, not \(R\), about the y-axis.",
            None,
        ),
    ]
    return _valued(
        _revolved(words, Y_AXIS),
        key,
        mistakes,
        rf"Disks across the y-axis, with radius \(x = {inverse.tex}\).",
        _integral(0, h, _squared(inverse.tex), "y"),
        f"disk y value {form}",
    )


def _safe(terms: dict, low, high) -> Fraction:
    """The integral, or -1 where it is irrational, which no option shows."""
    try:
        return _exact(terms, low, high)
    except Reject:
        return Fraction(-1)


def _washer_slips(outer: Graph, inner: Graph, low: int, high: int, axis_word: str) -> list:
    difference = _plus((outer.terms, 1), (inner.terms, -1))
    key = _safe(_rings(outer, inner), low, high)
    lazy = _safe(_plus((_lazy(outer.terms), 1), (_lazy(inner.terms), -1)), low, high)
    return [
        *_unsquared(lazy, key),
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


def _more_slips(inner: Graph, low: int, high: int) -> list:
    """The hole alone, where the outer disk was forgotten."""
    return [(_safe(_times(inner.terms, inner.terms), low, high), "This is the hole alone.", HOLE)]


def _value_washer_x(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS + _ABOUT_X + _ROOT_SQUARES + _CUBICS, _small)
    key = _exact(_rings(r.top, r.bottom), r.a, r.b)
    mistakes = _washer_slips(r.top, r.bottom, r.a, r.b, "x-axis")
    if r.d and r.right.terms is not None and r.left.terms is not None:
        mistakes.insert(
            1,
            (
                _safe(_rings(r.right, r.left), r.c, r.d),
                "This is the volume about the y-axis.",
                VARIABLE,
            ),
        )
    mistakes += _more_slips(r.bottom, r.a, r.b)
    return _valued(
        _revolved(r.words, X_AXIS),
        key,
        mistakes,
        rf"Cut across the x-axis, for x from {r.a} to {r.b}. Each cut is a washer.",
        _integral(r.a, r.b, _less(r.top.tex, r.bottom.tex)),
        f"washer x value {r.name}",
    )


def _value_washer_y(rng: Random) -> Draft:
    r = _between(rng, _BOTH_WAYS + _CURVES_IN_Y, _small)
    key = _exact(_rings(r.right, r.left), r.c, r.d)
    mistakes = _washer_slips(r.right, r.left, r.c, r.d, "y-axis")
    mistakes.insert(
        1,
        (
            _safe(_rings(r.top, r.bottom), r.a, r.b),
            "This is the volume about the x-axis.",
            VARIABLE,
        ),
    )
    mistakes += _more_slips(r.left, r.c, r.d)
    return _valued(
        _revolved(r.words, Y_AXIS),
        key,
        mistakes,
        rf"Cut across the y-axis, for y from {r.c} to {r.d}. Each cut is a washer.",
        _integral(r.c, r.d, _less(r.right.tex, r.left.tex), "y"),
        f"washer y value {r.name}",
    )


def _from_line(graph: Graph, axis: int) -> dict:
    """The terms of graph - axis."""
    return _plus((graph.terms, 1), ({Fraction(0): Fraction(axis)}, -1))


def _shift_slips(axis: int, outer: Graph, inner: Graph, low: int, high: int, around: str) -> list:
    """Slips when the line is at ``axis`` and ``outer`` is the graph farther from it."""
    difference = _plus((outer.terms, 1), (inner.terms, -1))
    shifted = _plus((outer.terms, 1), ({Fraction(0): Fraction(axis)}, -1))
    lazy = _safe(
        _plus((_lazy(_from_line(outer, axis)), 1), (_lazy(_from_line(inner, axis)), -1)), low, high
    )
    return [
        *_unsquared(lazy, _safe(_rings(outer, inner, axis), low, high)),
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
        _revolved(r.words, _line(name, axis)),
        key,
        _shift_slips(axis, outer, inner, low, high, around)
        + _more_slips(Graph(inner.tex, _from_line(inner, axis)), low, high),
        words,
        _integral(low, high, _less(*radii), var),
        f"shift {name} value {r.name} {axis}",
    )


def _value_shift_y(rng: Random) -> Draft:
    return _value_shift(rng, False)


def _value_shift_x(rng: Random) -> Draft:
    return _value_shift(rng, True)


_T1 = {
    "easy": (_disk_power, _disk_flat),
    "medium": (_washer_cubic, _washer_root),
    "hard": (_moved_power, _moved_root),
}
_T2 = {
    "easy": (_value_disk_x, _value_disk_y),
    "medium": (_value_washer_x, _value_washer_y),
    "hard": (_value_shift_y, _value_shift_x),
}


def draw_setup(rng: Random, level: str) -> Draft:
    return drawn(_T1[level], rng, level)


def draw_volume(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T2[level]], rng, level)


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
    for n in range(start, 81):
        if abs(gap(mpmath.mpf(n))) < mpmath.mpf("1e-9"):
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
        slack = mpmath.mpf("1e-9")  # the line may touch the region at a corner
        below = all(at <= bottom(x) + slack for x in samples)
        if not (below or all(at >= top(x) - slack for x in samples)):
            raise ValueError("the axis crosses the region")

        def ring(x):
            middle = (top(x) + bottom(x)) / 2
            return 2 * mpmath.pi * abs(middle - at) * (top(x) - bottom(x))

    return mpmath.quad(ring, [a, b])


def solve(q: Printed):
    question = plain_text([q.stem[-1]])
    if question not in (WHICH, HOW_MUCH, HOW_MUCH + PLACES):
        raise ValueError("a question this does not know")
    volume = _volume(plain_text(q.stem[:-1]))
    if question != WHICH:
        if q.options:
            raise ValueError("options under a typed question")
        return volume / mpmath.pi
    right = []
    for identifier, content in q.options:
        (tex,) = formulas(content)
        if r"\int" not in tex:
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
        est_seconds={"easy": 55, "medium": 70, "hard": 100},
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


def _s01(q, found):
    """The area of the washer: the strip at that x times the path of its middle."""
    one, two = _function(found[1]), _function(found[2])
    x = mpmath.mpf(found[3])
    low, high = sorted((one(x), two(x)))
    if low < 0:
        raise ValueError("not a washer about the x-axis")
    return settled((low + high) * (high - low))


def _s02(q, found):
    (table,) = [block for block in q.stem if block["type"] == "table"]
    if table["columns"] != [r"\(h\)", r"\(r(h)\)"]:
        raise ValueError("another table")
    rows = [(int(h), int(r)) for h, r in table["rows"]]
    total = sum((h - before) * r * r for (before, _), (h, r) in zip(rows, rows[1:]))
    return _pick(q, total * mpmath.pi)


def _s03(q, found):
    """The dashed line is read from the drawing."""
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    svg = (CONTENT / SKILL / figure["src"]).read_text(encoding="utf-8")
    frame = {
        name: float(re.search(rf'data-{name}="([-\d.]+)"', svg)[1])
        for name in ("ymax", "top", "scale")
    }
    drawn_at = float(re.search(r'class="revolution-axis"[^>]*y1="([\d.]+)"', svg)[1])
    axis = round(frame["ymax"] - (drawn_at - frame["top"]) / frame["scale"], 3)
    return _pick(q, _strips(_zero, _function(found[1]), 0, int(found[2]), axis))


def _s05(q, found):
    top, a, b = _function(found[1]), int(found[2]), int(found[3])
    half = _strips(_zero, top, a, b, 0) / 2
    h = mpmath.findroot(lambda h: _strips(_zero, top, a, h, 0) - half, (a, b), solver="illinois")
    return float(h)


def _s06(q, found):
    volume = mathread.read_expr(found[1])()

    def excess(k):
        return _strips(lambda x: x * x, lambda x: k * x, 0, k, 0) - volume

    return float(mpmath.findroot(excess, (mpmath.mpf("0.5"), 10), solver="illinois"))


_X = r"\\\(x\\\)"
_R = r"\\\(R\\\)"


def _s07(q, found) -> int:
    """Disks out to where the rest is too small to count."""
    top, start = _function(found[1]), int(found[2])
    volume = mpmath.quad(lambda x: mpmath.pi * top(x) ** 2, [start, mpmath.inf])
    return settled(volume / mpmath.pi)


def _s09(q, found) -> str:
    (figure,) = [block for block in q.stem if block["type"] == "figure"]
    spec = (CONTENT / SKILL / figure["src"]).with_suffix(".yaml").read_text(encoding="utf-8")
    axis = int(re.search(r"axis:\s*\n\s*y: (-?\d+)", spec)[1])
    at = (int(found[1]) + int(found[2])) / 2
    heights = [_drawn_height(q, name, at) for name in ("f", "g")]
    radii = sorted((abs(axis - height) for height in heights), reverse=True)
    math = r"\\\(((?:(?!\\\)).)*)\\\)"
    right = []
    for identifier, content in q.options.items():
        outer, inner = (function(tex)(at) for tex in re.findall(math, plain_text(content)))
        if abs(outer - radii[0]) < 0.01 and abs(inner - radii[1]) < 0.01:
            right.append(identifier)
    (identifier,) = right
    return identifier


def _drawn_height(q, name: str, x) -> float:
    points = drawn_curve(SKILL, q, name)
    (x0, y0), (x1, y1) = next(p for p in zip(points, points[1:]) if p[0][0] <= x <= p[1][0])
    return y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def _s10(q, found) -> int:
    a, b = int(found[1]), int(found[2])
    steps = 2000
    width = (b - a) / steps
    total = sum(_drawn_height(q, "f", a + (i + 0.5) * width) ** 2 * width for i in range(steps))
    return Fraction(round(total, 1)).limit_denominator(10)


def _s13(q, found) -> Fraction:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [[int(cell) for cell in row] for row in table["rows"]]
    if (rows[0][0], rows[-1][0]) != (int(found[1]), int(found[2])):
        raise ValueError("the table does not span the interval")
    return sum(
        Fraction(x1 - x0, 2) * (f0**2 - g0**2 + f1**2 - g1**2)
        for (x0, f0, g0), (x1, f1, g1) in zip(rows, rows[1:])
    )


def _s14(q, found) -> Fraction:
    line, end, volume = function(found[1]), int(found[2]), int(found[3])

    def solid(k):
        return mpmath.quad(lambda x: (line(x) - k) ** 2 - k**2, [0, end])

    return settled(mpmath.findroot(lambda k: solid(k) - volume, -1))


def _s15(q, found) -> int:
    length, above, about_axis, line = (int(found[i]) for i in (1, 3, 5, 6))
    if {int(found[2]), int(found[4])} != {length} or line >= 0:
        raise ValueError("another interval or line")
    out = -line
    # the radius is f + out and the hole out: what is left is f^2 + 2 out f
    return about_axis + 2 * out * above


CHECKS = {
    "s01": when_asked(
        (
            r"Let " + _R + r" be the region enclosed by the graphs of \\\(y = " + _TEX + r"\\\) "
            r"and \\\(y = " + _TEX + r"\\\)\. " + _R + r" is revolved about the " + _X + r"-axis\.",
            r"The cross section of the solid perpendicular to the " + _X + r"-axis at "
            r"\\\(x = (\d+)\\\) has area \\\(k\\pi\\\)\. What is \\\(k\\\)\?",
        ),
        _s01,
    ),
    "s02": when_asked(
        (
            r"A vase is 12 centimeters tall\. At height \\\(h\\\) centimeters above its base, a "
            r"horizontal cross section of the vase is a disk of radius \\\(r\(h\)\\\) "
            r"centimeters\. The table gives some values of \\\(r\(h\)\\\)\.",
            r"A right Riemann sum with the three subintervals in the table approximates the "
            r"volume of the vase\. What is that approximation, in cubic centimeters\?",
        ),
        _s02,
    ),
    "s03": when_asked(
        (
            r"The shaded region " + _R + r" is bounded by the graph of \\\(y = " + _TEX + r"\\\), "
            r"the " + _X + r"-axis, and the line \\\(x = (\d+)\\\)\. " + _R + r" is revolved "
            r"about the dashed line\.",
            r"Which integral gives the volume of the solid\?",
        ),
        _s03,
    ),
    "s05": when_asked(
        (
            r"The region bounded by the graph of \\\(y = " + _TEX + r"\\\), the " + _X + r"-axis, "
            r"and the lines \\\(x = (\d+)\\\) and \\\(x = (\d+)\\\) is revolved about the "
            + _X
            + r"-axis\. The plane \\\(x = h\\\) divides the solid into two parts of equal "
            r"volume\.",
            r"What is \\\(h\\\)\?",
        ),
        _s05,
    ),
    "s06": when_asked(
        (
            r"Let \\\(k\\\) be a positive constant\. The region enclosed by the graphs of "
            r"\\\(y = kx\\\) and \\\(y = x\^\{2\}\\\) is revolved about the " + _X + r"-axis, "
            r"and the volume of the solid is \\\((.*?)\\\)\.",
            r"What is \\\(k\\\)\?",
        ),
        _s06,
    ),
    "s07": asked(
        r"Let \(R\) be the unbounded region between the graph of \(y = §\) and the \(x\)-axis "
        r"for \(x \ge §\). \(R\) is revolved about the \(x\)-axis.",
        r"The volume of the solid is \(k\pi\). What is \(k\)?",
        check=_s07,
    ),
    "s09": asked(
        r"The shaded region \(R\) is revolved about the dashed line. What are the outer and "
        r"inner radii of the washer at \(x\), for \(§ < x < §\)?",
        check=_s09,
    ),
    "s10": asked(
        r"The region between the graph of \(f\) and the \(x\)-axis, for \(§ \le x \le §\), is "
        r"revolved about the \(x\)-axis. The volume of the solid is \(k\pi\). What is \(k\)?",
        check=_s10,
    ),
    "s13": asked(
        r"The functions \(f\) and \(g\) are continuous, and \(f(x) > g(x) > 0\) on \([§, "
        r"§]\). The region between their graphs is revolved about the \(x\)-axis. A "
        r"trapezoidal sum with the two subintervals in the table estimates the volume as "
        r"\(k\pi\). What is \(k\)?",
        check=_s13,
    ),
    "s14": asked(
        r"Let \(k < 0\). The region bounded by the line \(y = §\), the \(x\)-axis and the "
        r"line \(x = §\) is revolved about the line \(y = k\), and the volume of the solid is "
        r"\(§\pi\). What is \(k\)?",
        check=_s14,
    ),
    "s15": asked(
        r"The function \(f\) is continuous, \(f(x) \ge 0\) on \([0, §]\), and \(\int_{0}^{§} "
        r"f(x)\,dx = §\). When the region between the graph of \(f\) and the \(x\)-axis on "
        r"\([0, §]\) is revolved about the \(x\)-axis, the volume is \(§\pi\). When it is "
        r"revolved about the line \(y = §\), the volume is \(k\pi\). What is \(k\)?",
        check=_s15,
    ),
}
