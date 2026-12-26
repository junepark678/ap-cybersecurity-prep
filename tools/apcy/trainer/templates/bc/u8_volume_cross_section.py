r"""Variants for Calculus BC, ``bc-u8-volume-cross-section``.

``t1`` mixes typed numbers and choices of an integral. Easy: a solid whose cross-section area is
given; the integral on the region under a graph. Medium: a shape on the region between a line and a
parabola, or on a disk; the integral on a base between two graphs. Hard: sections across the
y-axis; rectangles whose height varies; the integral on a region beside the y-axis.

The options of the choice forms: at easy, one side with the factors of four shapes; at medium,
two shapes a student mixes up (such as a leg and a hypotenuse in the base) times two directions
of slicing; at hard, the same two shapes times the two sides that a horizontal section of this
curve could have, from the y-axis to the graph or from the graph to the line x = b. Each option is
the key as often as the others.

``draw`` integrates polynomials by formula. ``solve`` reads the printed base and shape, finds the
length of each section numerically and integrates the area of the shape by quadrature.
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

SKILL = "bc-u8-volume-cross-section"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

SHAPE = "wrong-shape"
RADIUS = "diameter-as-radius"
SIDE = "side-length"
VARIABLE = "wrong-variable"

UNDER = (
    r"The base of a solid is the region between the graph of \(y = {f}\) and the \(x\)-axis for "
    r"\(0 \le x \le {b}\)."
)
BETWEEN = (
    r"The base of a solid is the region enclosed by the graphs of \(y = {f}\) and \(y = {g}\)."
)
DISK = r"The base of a solid is the disk \(x^{{2}} + y^{{2}} \le {square}\)."
CORNER = (
    r"The base of a solid is the region in the first quadrant bounded by the graph of "
    r"\(y = {f}\), the \(y\)-axis and the line \(y = {c}\)."
)
GIVEN = (
    r"A solid lies between \(x = 0\) and \(x = {b}\). Its cross section at \(x\), perpendicular "
    r"to the \(x\)-axis, has area \(A(x) = {area}\)."
)
SECTIONS = r"Each cross section perpendicular to the \({axis}\)-axis is {shape}."
SHAPES = {
    "square": "a square with a side in the base",
    "rectangle": r"a rectangle of height {h} with a side in the base",
    "semicircle": "a semicircle with its diameter in the base",
    "leg": "an isosceles right triangle with a leg in the base",
    "hypotenuse": "an isosceles right triangle with its hypotenuse in the base",
    "equilateral": "an equilateral triangle with a side in the base",
}
VOLUME = "What is the volume of the solid?"
PI_VOLUME = r"The volume of the solid is \(k\pi\). What is \(k\)?"
ROOT_VOLUME = r"The volume of the solid is \(k\sqrt{3}\). What is \(k\)?"
WHICH = "Which integral gives the volume of the solid?"


# Two shapes a student mixes up: (words, factor of s squared, how the area follows).
PAIRS = {
    "semicircle": (
        (
            "a semicircle with its diameter in the base",
            r"\frac{{\pi}}{{8}}",
            r"The radius is \(\frac{{s}}{{2}}\), so the area is \(\frac{{\pi}}{{8}}s^{{2}}\).",
        ),
        (
            "a quarter circle with a radius in the base",
            r"\frac{{\pi}}{{4}}",
            r"The radius is \(s\), so the area is \(\frac{{\pi}}{{4}}s^{{2}}\).",
        ),
    ),
    "triangle": (
        (
            "an isosceles right triangle with a leg in the base",
            r"\frac{{1}}{{2}}",
            r"Both legs are \(s\), so the area is \(\frac{{1}}{{2}}s^{{2}}\).",
        ),
        (
            "an isosceles right triangle with its hypotenuse in the base",
            r"\frac{{1}}{{4}}",
            r"The legs are \(\frac{{s}}{{\sqrt{{2}}}}\), so the area is "
            r"\(\frac{{1}}{{4}}s^{{2}}\).",
        ),
    ),
    "square": (
        ("a square with a side in the base", "", r"The area is \(s^{{2}}\)."),
        (
            "a square with a diagonal in the base",
            r"\frac{{1}}{{2}}",
            r"The diagonal is \(s\), so the area is \(\frac{{1}}{{2}}s^{{2}}\).",
        ),
    ),
    "rectangle": (
        (
            "a rectangle with a side in the base and a height {k} times that side",
            "{k}",
            r"The height is \({k}s\), so the area is \({k}s^{{2}}\).",
        ),
        (
            "a rectangle with a side in the base, and that side is {k} times the height",
            r"\frac{{1}}{{{k}}}",
            r"The height is \(\frac{{s}}{{{k}}}\), so the area is \(\frac{{1}}{{{k}}}s^{{2}}\).",
        ),
    ),
}


def _times_unit(key: Fraction, unit: str) -> str:
    """The value as printed: ``k`` alone, or ``k`` times pi or a root, without a coefficient 1."""
    return mathwrite.term(key, unit) if unit else mathwrite.number(key)


def _four_shapes(rng: Random, base: tuple) -> Draft:
    """``base`` is (name, statement, side and end across x, side and end across y)."""
    name, statement, *slicing = base
    sides = {"x": slicing[:2], "y": slicing[2:]}
    pair = rng.choice(sorted(PAIRS))
    k = rng.choice((2, 3, 4))
    which, axis = rng.randrange(2), rng.choice("xy")
    other = "y" if axis == "x" else "x"

    def integral(shape: int, var: str) -> str:
        side, end = sides[var]
        factor = PAIRS[pair][shape][1].format(k=k)
        return rf"{factor}\int_{{0}}^{{{end}}} \left({side}\right)^{{2}}\,d{var}"

    words, _, how = (part.format(k=k) for part in PAIRS[pair][which])
    swapped = PAIRS[pair][1 - which][0].format(k=k)
    rows = [
        (rf"\({integral(which, axis)}\)", "The side and the area both fit the question.", None),
        (rf"\({integral(1 - which, axis)}\)", f"This is for {swapped}.", SHAPE),
        (
            rf"\({integral(which, other)}\)",
            rf"This is for sections perpendicular to the \({other}\)-axis.",
            VARIABLE,
        ),
        (
            rf"\({integral(1 - which, other)}\)",
            rf"This is for {swapped}, cut perpendicular to the \({other}\)-axis.",
            VARIABLE,
        ),
    ]
    values = [mathread.read_expr(text[2:-2])() for text, _, _ in rows]
    if any(abs(x - y) < mpmath.mpf("1e-9") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two integrals of one value")
    side, end = sides[axis]
    return four(
        [statement, SECTIONS.format(axis=axis, shape=words), WHICH],
        rows,
        work(
            rf"Across the \({axis}\)-axis the side of a section is \(s = {side}\), for "
            rf"\({axis}\) from 0 to {end}. {how}",
            integral(which, axis),
        ),
        identity=f"{name} {pair} {which} {axis}",
    )


# -- easy -------------------------------------------------------------------


def _e_given(rng: Random) -> Draft:
    b = rng.randint(2, 6)
    a2, a1, a0 = rng.choice((0, 3, 6)), rng.choice((0, 2, 4)), rng.randint(1, 9)
    if not a2 and not a1:
        a1 = 2
    area = mathwrite.polynomial({2: a2, 1: a1, 0: a0})
    at = lambda x: a2 * x * x + a1 * x + a0  # noqa: E731
    key = Fraction(a2 * b**3, 3) + Fraction(a1 * b**2, 2) + a0 * b
    slips = [
        (
            at(b) - at(0),
            "This is the change in the area. The volume is the integral of the area.",
            None,
        ),
        (at(b) * b, "This treats the solid as a prism with the last cross section.", None),
        (
            a2 * b**3 + a1 * b**2 + a0 * b,
            "Divide by the new exponent when you integrate.",
            None,
        ),
        (at(b), "This is the area of one cross section.", SIDE),
    ]
    return number(
        [GIVEN.format(b=b, area=area), VOLUME],
        key,
        slips,
        work(
            "The volume is the integral of the cross-section area.",
            rf"\int_{{0}}^{{{b}}} \left({area}\right)\,dx = {mathwrite.number(key)}",
        ),
        identity=f"given {area} {b}",
        places=True,
    )


def _under_base(rng: Random) -> tuple:
    """(name, side, end) of a region under a graph, from x = 0."""
    kind = rng.choice(
        ("root", "square", "line", "cube", "fall", "dome", "exp", "sine", "cosine", "over", "ln")
    )
    c, k = rng.randint(1, 3), rng.randint(1, 3)
    if kind == "root":
        side, end = mathwrite.term(c, r"\sqrt{x}"), str(k * k)
    elif kind == "square":
        side, end = "x^{2}", str(k + 1)
    elif kind == "line":
        side, end = mathwrite.term(c + 1, "x"), str(rng.randint(2, 5))
    elif kind == "cube":
        side, end = "x^{3}", str(rng.randint(1, 2))
    elif kind == "fall":
        side, end = f"{k + c} - x", str(k + c)
    elif kind == "dome":
        side, end = f"{k * k} - x^{{2}}", str(k)
    elif kind == "exp":
        side, end = "e^{x}", str(rng.randint(1, 2))
    elif kind == "sine":
        side, end = mathwrite.term(c, r"\sin x"), r"\pi"
    elif kind == "cosine":
        side, end = mathwrite.term(c, r"\cos x"), r"\frac{\pi}{2}"
    elif kind == "over":
        side, end = rf"\frac{{{c}}}{{x + 1}}", str(rng.randint(1, 4))
    else:
        side, end = r"\ln\left(x + 1\right)", str(rng.randint(1, 4))
    return kind, side, end


# (words, factor of s squared, how the area follows)
BASIC = (
    PAIRS["triangle"][0],
    PAIRS["triangle"][1],
    PAIRS["semicircle"][0],
    (
        "an equilateral triangle with a side in the base",
        r"\frac{{\sqrt{{3}}}}{{4}}",
        r"An equilateral triangle of side \(s\) has area \(\frac{{\sqrt{{3}}}}{{4}}s^{{2}}\).",
    ),
)


def _e_four(rng: Random) -> Draft:
    """One side, four shapes: the question is which area formula the shape named has."""
    kind, side, end = _under_base(rng)
    shape = rng.randrange(4)
    shapes = [tuple(part.format() for part in row) for row in BASIC]

    def integral(factor: str) -> str:
        return rf"{factor}\int_{{0}}^{{{end}}} \left({side}\right)^{{2}}\,dx"

    words, factor, how = shapes[shape]
    rows = [(rf"\({integral(factor)}\)", "The side and the area both fit the question.", None)]
    rows += [
        (rf"\({integral(other)}\)", f"This is for {named}.", SHAPE)
        for i, (named, other, _) in enumerate(shapes)
        if i != shape
    ]
    return four(
        [UNDER.format(f=side, b=end), SECTIONS.format(axis="x", shape=words), WHICH],
        rows,
        work(
            rf"The side of a section is \(s = {side}\), for \(x\) from 0 to \({end}\). {how}",
            integral(factor),
        ),
        identity=f"under {kind} {shape}",
    )


# -- medium -----------------------------------------------------------------


def _enclosed_base(kind: str, n: int) -> tuple:
    """(statement lines, side and end across x, side and end across y) of one region between two
    graphs through the origin, whose size ``n`` sets."""
    if kind == "line":
        return (
            (mathwrite.term(n, "x"), "x^{2}"),
            mathwrite.polynomial({2: -1, 1: n}),
            n,
            rf"\sqrt{{y}} - \frac{{y}}{{{n}}}",
            n * n,
        )
    if kind == "root":
        return (
            (mathwrite.term(n, r"\sqrt{x}"), "x"),
            mathwrite.signed_sum([(n, r"\sqrt{x}"), (-1, "x")]),
            n * n,
            rf"y - \frac{{y^{{2}}}}{{{n * n}}}",
            n * n,
        )
    return (
        (f"{n * n}x", "x^{3}"),
        rf"{n * n}x - x^{{3}}",
        n,
        rf"\sqrt[3]{{y}} - \frac{{y}}{{{n * n}}}",
        n**3,
    )


SIZES = {"line": (2, 3, 4, 5, 6), "root": (2, 3, 4), "cube": (2, 3)}
FIRST_QUADRANT = (
    r"The base of a solid is the region in the first quadrant enclosed by the graphs of "
    r"\(y = {f}\) and \(y = {g}\)."
)


def _measures(kind: str, n: int, axis: str) -> tuple:
    """Across ``axis``: the integrals of the side squared, of the side, and of the difference of
    the squares of the two graphs."""
    x = axis == "x"
    if kind == "line":
        return (
            Fraction(n ** (5 if x else 4), 30),
            Fraction(n**3, 6),
            Fraction(2 * n**5, 15) if x else Fraction(n**4, 6),
        )
    if kind == "root":
        return (
            Fraction(n**6, 30),
            Fraction(n**4, 6),
            Fraction(n**6, 6) if x else Fraction(2 * n**6, 15),
        )
    return (
        Fraction(8 * n ** (7 if x else 5), 105),
        Fraction(n**4, 4),
        Fraction(4 * n**7, 21) if x else Fraction(4 * n**5, 15),
    )


def _m_between(rng: Random) -> Draft:
    """One of four shapes on a region between two graphs, cut across either axis."""
    kind = rng.choice(tuple(SIZES))
    # the larger cubic region gives numbers such as 5832/35
    n = 2 if kind == "cube" else rng.choice(SIZES[kind])
    shape = rng.choice(("semicircle", "equilateral", "square", "leg"))
    axis = rng.choice("xy")
    other = "y" if axis == "x" else "x"
    graphs, *sides = _enclosed_base(kind, n)
    side, end = sides[:2] if axis == "x" else sides[2:]
    squared, plain, difference = _measures(kind, n, axis)
    factor = {
        "semicircle": Fraction(1, 8),
        "equilateral": Fraction(1, 4),
        "square": Fraction(1),
        "leg": Fraction(1, 2),
    }[shape]
    key = factor * squared
    if key < Fraction(1, 10):
        raise Reject("too small for a typed decimal")
    squares = (
        factor * difference,
        "The side is the difference of the two graphs, squared, not the difference of the squares.",
        SIDE,
    )
    if shape == "semicircle":
        slips = [
            (4 * key, "The side in the base is the diameter, so halve it for the radius.", RADIUS),
            (2 * key, "This is for a full circle. A semicircle has half of its area.", RADIUS),
            squares,
        ]
    elif shape == "equilateral":
        slips = [(squared / 2, r"A right triangle has area half of \(s^{2}\).", SHAPE), squares]
    elif shape == "leg":
        slips = [(squared, r"A right triangle has half of \(s^{2}\).", SHAPE), squares]
    else:
        slips = [squares]
    across = factor * _measures(kind, n, other)[0]
    if across != key:
        slips.append(
            (across, rf"This is for sections perpendicular to the \({other}\)-axis.", VARIABLE)
        )
    slips.append((factor * plain, "The area of a section uses the side squared.", SIDE))
    if kind == "cube":
        statement = FIRST_QUADRANT.format(f=graphs[0], g=graphs[1])
    else:
        one, two = rng.sample(graphs, 2)
        statement = BETWEEN.format(f=one, g=two)
    unit, question = {
        "semicircle": (r"\pi", PI_VOLUME),
        "equilateral": (r"\sqrt{3}", ROOT_VOLUME),
    }.get(shape, ("", VOLUME))
    front = "" if factor == 1 else mathwrite.number(factor)
    return number(
        [statement, SECTIONS.format(axis=axis, shape=SHAPES[shape]), question],
        key,
        slips,
        work(
            rf"Across the \({axis}\)-axis the side of a section is \(s = {side}\), for "
            rf"\({axis}\) from 0 to {end}.",
            rf"{front}{unit}\int_{{0}}^{{{end}}} \left({side}\right)^{{2}}\,d{axis} = "
            rf"{_times_unit(key, unit)}",
        ),
        identity=f"between {kind} {shape} {axis}",
        places=True,
    )


def _m_disk(rng: Random) -> Draft:
    r = rng.randint(1, 9)
    shape = rng.choice(("square", "leg", "hypotenuse"))
    part = {"square": Fraction(1), "leg": Fraction(1, 2), "hypotenuse": Fraction(1, 4)}[shape]
    key = part * Fraction(16 * r**3, 3)
    slips = [
        (key / 4, "The side is the whole chord, from the bottom of the circle to the top.", SIDE),
        (key / 2, "The disk reaches from -r to r. This is half of it.", SIDE),
    ]
    if shape != "square":
        slips.append((key / part, "This is the volume with square sections.", SHAPE))
    front = "" if 4 * part == 1 else mathwrite.number(4 * part)
    return number(
        [DISK.format(square=r * r), SECTIONS.format(axis="x", shape=SHAPES[shape]), VOLUME],
        key,
        slips,
        work(
            "The side is the chord of length twice the root of r squared less x squared.",
            rf"\int_{{-{r}}}^{{{r}}} {front}\left({r * r} - x^{{2}}\right)\,dx = "
            rf"{mathwrite.number(key)}",
        ),
        identity=f"disk {shape}",
        places=True,
    )


def _m_four(rng: Random) -> Draft:
    kind = rng.choice(tuple(SIZES))
    n = rng.choice(SIZES[kind])
    graphs, *sides = _enclosed_base(kind, n)
    form = FIRST_QUADRANT if kind == "cube" else BETWEEN
    return _four_shapes(rng, (f"between {kind}", form.format(f=graphs[0], g=graphs[1]), *sides))


# -- hard -------------------------------------------------------------------


def _h_across(rng: Random) -> Draft:
    curve = rng.choice(("square", "cube", "line"))
    shape = rng.choice(("square", "leg", "semicircle"))
    part = {"square": Fraction(1), "leg": Fraction(1, 2), "semicircle": Fraction(1, 8)}[shape]
    # c is the top; squared and plain are the integrals of the side squared and of the side up to
    # it, along is that of the side squared across the x-axis
    if curve == "square":
        k = rng.randint(2, 6)
        f, c, side, inside = "x^{2}", k * k, r"\sqrt{y}", "y"
        squared, plain = Fraction(c * c, 2), Fraction(2 * k**3, 3)
        along = Fraction(8 * k**5, 15)
    elif curve == "cube":
        k = rng.randint(1, 2)
        f, c, side, inside = "x^{3}", k**3, r"\sqrt[3]{y}", r"y^{\frac{2}{3}}"
        squared, plain = Fraction(3 * k**5, 5), Fraction(3 * k**4, 4)
        along = Fraction(9 * k**7, 14)
    else:
        m, t = rng.randint(2, 5), rng.randint(1, 3)
        f, c, side = mathwrite.term(m, "x"), m * t, rf"\frac{{y}}{{{m}}}"
        inside = rf"\frac{{y^{{2}}}}{{{m * m}}}"
        squared, plain = Fraction(m * t**3, 3), Fraction(m * t**2, 2)
        along = Fraction(m * m * t**3, 3)
    key = part * squared
    slips = [
        (
            part * along,
            r"These are sections across the \(x\)-axis. Across the \(y\)-axis the side runs from "
            r"the \(y\)-axis to the graph.",
            VARIABLE,
        ),
        (part * plain, "Square the side. This is the integral of the side.", SIDE),
    ]
    if shape == "semicircle":
        slips.insert(0, (4 * key, "The side is the diameter, so the radius is half of it.", RADIUS))
    question = PI_VOLUME if shape == "semicircle" else VOLUME
    front = "" if part == 1 else mathwrite.number(part)
    unit = r"\pi" if shape == "semicircle" else ""
    return number(
        [CORNER.format(f=f, c=c), SECTIONS.format(axis="y", shape=SHAPES[shape]), question],
        key,
        slips,
        work(
            rf"Across the \(y\)-axis the side is \(x = {side}\), for \(y\) from 0 to {c}.",
            rf"{front}{unit}\int_{{0}}^{{{c}}} {inside}\,dy = {_times_unit(key, unit)}",
        ),
        identity=f"across {curve} {shape}",
        places=True,
    )


def _h_height(rng: Random) -> Draft:
    k, j = rng.randint(2, 7), rng.randint(1, 4)
    side = f"{k} - x"
    height = f"x + {j}"
    key = Fraction(j * k * k, 2) + Fraction(k**3, 6)
    slips = [
        (
            Fraction((k + j) * k * k, 2),
            "The height changes with x and stays inside the integral.",
            SHAPE,
        ),
        (Fraction(k**3, 3), "This squares the side. A rectangle is side times height.", SHAPE),
    ]
    factor = rf"\left({height}\right)"
    return number(
        [
            UNDER.format(f=side, b=k),
            rf"The cross section at \(x\), perpendicular to the \(x\)-axis, is a rectangle of "
            rf"height \({height}\) with a side in the base.",
            VOLUME,
        ],
        key,
        slips,
        work(
            "The area of the section is the side times the height.",
            rf"\int_{{0}}^{{{k}}} {factor}\left({side}\right)\,dx = {mathwrite.number(key)}",
        ),
        identity=f"height {k} {j}",
        places=True,
    )


def _h_four(rng: Random) -> Draft:
    """Sections across the y-axis of a region that lies beside the y-axis in half of the draws and
    under the graph in the other half, so the stem decides which side the integral holds."""
    kind, beside = rng.choice(("square", "cube", "root")), rng.random() < 0.5
    if kind == "square":
        b = rng.randint(2, 5)
        f, top, graph = "x^{2}", b * b, r"\sqrt{y}"
    elif kind == "cube":
        b = rng.randint(1, 3)
        f, top, graph = "x^{3}", b**3, r"\sqrt[3]{y}"
    else:
        c, k = rng.randint(1, 3), rng.randint(1, 3)
        f, top, b = mathwrite.term(c, r"\sqrt{x}"), c * k, k * k
        graph = r"y^{2}" if c == 1 else rf"\frac{{y^{{2}}}}{{{c * c}}}"
    pair, times = rng.choice(sorted(PAIRS)), rng.choice((2, 3, 4))
    which = rng.randrange(2)
    from_axis, from_line = graph, f"{b} - {graph}"
    side, wrong = (from_axis, from_line) if beside else (from_line, from_axis)
    not_this = (
        rf"This side runs from the graph to \(x = {b}\). Here the region lies between the "
        r"\(y\)-axis and the graph."
        if beside
        else r"This side runs from the \(y\)-axis to the graph. Here the region lies under the "
        rf"graph, out to \(x = {b}\)."
    )

    def integral(shape: int, across: str) -> str:
        factor = PAIRS[pair][shape][1].format(k=times)
        return rf"{factor}\int_{{0}}^{{{top}}} \left({across}\right)^{{2}}\,dy"

    words, _, how = (part.format(k=times) for part in PAIRS[pair][which])
    swapped = PAIRS[pair][1 - which][0].format(k=times)
    rows = [
        (rf"\({integral(which, side)}\)", "The side and the area both fit the question.", None),
        (rf"\({integral(which, wrong)}\)", not_this, SIDE),
        (rf"\({integral(1 - which, side)}\)", f"This is for {swapped}.", SHAPE),
        (
            rf"\({integral(1 - which, wrong)}\)",
            f"{not_this} It is for {swapped}, too.",
            SIDE,
        ),
    ]
    values = [mathread.read_expr(text[2:-2])() for text, _, _ in rows]
    if any(abs(x - y) < mpmath.mpf("1e-5") for i, x in enumerate(values) for y in values[:i]):
        raise Reject("two integrals of one value")
    statement = CORNER.format(f=f, c=top) if beside else UNDER.format(f=f, b=b)
    return four(
        [statement, SECTIONS.format(axis="y", shape=words), WHICH],
        rows,
        work(
            rf"Across the \(y\)-axis the side of a section runs along \(x\): here it is "
            rf"\(s = {side}\), for \(y\) from 0 to {top}. {how}",
            integral(which, side),
        ),
        identity=f"across {kind} {beside} {pair} {which}",
    )


_T1 = {
    "easy": (_e_given, _e_four),
    "medium": (_m_between, _m_disk, _m_four),
    "hard": (_h_across, _h_height, _h_four),
}


def draw(rng: Random, level: str) -> Draft:
    return drawn([unprinted(f) for f in _T1[level]], rng, level)


# -- solving ------------------------------------------------------------------

_TEX = r"((?:(?!\\\)).)*)"
_PLACES = " Give a fraction or a decimal to three places."


def _region(line: str) -> tuple:
    """(floor, roof, first x, last x) of a printed base other than the disk."""
    zero = mpmath.mpf(0)
    if found := re.fullmatch(
        r"The base of a solid is the region between the graph of \\\(y = " + _TEX + r"\\\) and "
        r"the \\\(x\\\)-axis for \\\(0 \\le x \\le " + _TEX + r"\\\)\.",
        line,
    ):
        f = function(found[1])
        return (lambda x: zero), f, zero, mathread.read_expr(found[2])()
    if found := re.fullmatch(
        r"The base of a solid is the region (?:in the first quadrant )?enclosed by the graphs of "
        r"\\\(y = " + _TEX + r"\\\) and \\\(y = " + _TEX + r"\\\)\.",
        line,
    ):
        f, g = function(found[1]), function(found[2])
        points = [mpmath.mpf(i) / 100 + mpmath.mpf("0.0037") for i in range(4000)]
        end = sign_changes(lambda x: f(x) - g(x), points)[-1][0]
        return (lambda x: min(f(x), g(x))), (lambda x: max(f(x), g(x))), zero, end
    found = match(
        r"The base of a solid is the region in the first quadrant bounded by the graph of "
        r"\\\(y = " + _TEX + r"\\\), the \\\(y\\\)-axis and the line \\\(y = (\d+)\\\)\.",
        line,
    )
    f, top = function(found[1]), mpmath.mpf(found[2])
    low, high = zero, mpmath.mpf(1000)
    for _ in range(70):
        middle = (low + high) / 2
        low, high = (middle, high) if f(middle) < top else (low, middle)
    return f, (lambda x: top), zero, low


def _where(f, y, first, last, below: bool) -> tuple:
    """The part of [first, last] where the monotone f is below (or above) the height y."""
    fits = (lambda v: v <= y) if below else (lambda v: v >= y)
    at_first, at_last = fits(f(first)), fits(f(last))
    if at_first == at_last:
        return (first, last) if at_first else (first, first)
    low, high = first, last
    for _ in range(70):
        middle = (low + high) / 2
        low, high = (middle, high) if fits(f(middle)) == at_first else (low, middle)
    return (first, low) if at_first else (low, last)


def _base(line: str, axis: str) -> tuple:
    """(length of the section as a function of the variable, low, high) of the printed base."""
    if found := re.fullmatch(
        r"The base of a solid is the disk \\\(x\^\{2\} \+ y\^\{2\} \\le (\d+)\\\)\.", line
    ):
        r = mpmath.sqrt(int(found[1]))
        return (lambda t: 2 * mpmath.sqrt(max(r * r - t * t, 0))), -r, r
    floor, roof, first, last = _region(line)
    if axis == "x":
        return (lambda x: abs(roof(x) - floor(x))), first, last
    ends = [floor(first), floor(last), roof(first), roof(last)]

    def width(y):
        low, high = _where(floor, y, first, last, True)
        left, right = _where(roof, y, first, last, False)
        return max(min(high, right) - max(low, left), 0)

    return width, min(ends), max(ends)


def _area_of(line: str) -> tuple:
    """(axis the sections are perpendicular to, area of a section from its side)."""
    if found := re.fullmatch(
        r"The cross section at \\\(x\\\), perpendicular to the \\\(x\\\)-axis, is a rectangle of "
        r"height \\\(" + _TEX + r"\\\) with a side in the base\.",
        line,
    ):
        height = function(found[1])
        return "x", lambda side, at: side * height(at)
    axis, shape = match(
        r"Each cross section perpendicular to the \\\(([xy])\\\)-axis is (.+)\.", line
    ).groups()
    fixed = {
        "a square with a side in the base": lambda s: s**2,
        # the side of a square is its diagonal over root 2
        "a square with a diagonal in the base": lambda s: (s / mpmath.sqrt(2)) ** 2,
        "a semicircle with its diameter in the base": lambda s: mpmath.pi * (s / 2) ** 2 / 2,
        "a quarter circle with a radius in the base": lambda s: mpmath.pi * s**2 / 4,
        "an isosceles right triangle with a leg in the base": lambda s: s * s / 2,
        # legs s / sqrt 2
        "an isosceles right triangle with its hypotenuse in the base": lambda s: (
            (s / mpmath.sqrt(2)) ** 2 / 2
        ),
        "an equilateral triangle with a side in the base": lambda s: mpmath.sqrt(3) / 4 * s**2,
    }
    if shape in fixed:
        return axis, lambda side, at: fixed[shape](side)
    if found := re.fullmatch(
        r"a rectangle with a side in the base and a height (\d+) times that side", shape
    ):
        return axis, lambda side, at: side * (int(found[1]) * side)
    found = match(
        r"a rectangle with a side in the base, and that side is (\d+) times the height", shape
    )
    return axis, lambda side, at: side * (side / int(found[1]))


def _volume(q: Printed):
    axis, area = _area_of(plain_text([q.stem[1]]))
    side, low, high = _base(plain_text(q.stem[:1]), axis)
    # A side is found by bisection, good to about 20 digits. A quadrature asked for more than its
    # integrand holds runs to its last level.
    with mpmath.workdps(20):
        return mpmath.quad(lambda t: area(side(t), t), [low, high])


def solve(q: Printed):
    last = plain_text([q.stem[-1]]).removesuffix(_PLACES)
    if last == "Which integral gives the volume of the solid?":
        truth = _volume(q)
        return [
            identifier
            for identifier, content in q.options
            if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-6")
        ]
    if found := re.fullmatch(
        r"A solid lies between \\\(x = 0\\\) and \\\(x = (\d+)\\\)\. Its cross section at "
        r"\\\(x\\\), perpendicular to the \\\(x\\\)-axis, has area \\\(A\(x\) = "
        + _TEX
        + r"\\\)\.",
        plain_text(q.stem[:1]),
    ):
        if last != "What is the volume of the solid?":
            raise ValueError("a question this does not know")
        value = mpmath.quad(function(found[2]), [0, int(found[1])])
    else:
        value = _volume(q)
        if last == r"The volume of the solid is \(k\pi\). What is \(k\)?":
            value /= mpmath.pi
        elif last == r"The volume of the solid is \(k\sqrt{3}\). What is \(k\)?":
            value /= mpmath.sqrt(3)
        elif last != "What is the volume of the solid?":
            raise ValueError("a question this does not know")
    return Fraction(float(value)).limit_denominator(1000)


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 60, "medium": 110, "hard": 130},
        author=AUTHOR,
    ),
]


# -- machine checks of the hand-written questions ------------------------------


def _exact(value) -> Fraction:
    return Fraction(float(value)).limit_denominator(100)


def _of_options(q, truth) -> str:
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-6")
    ]
    return identifier


def _s02(q, found) -> Fraction:
    f = function(found[1])
    return _exact(mpmath.quad(lambda x: f(x) ** 2, [int(found[2]), int(found[3])]))


def _s03(q, found) -> Fraction:
    (rows,) = [block["rows"] for block in q.stem if block["type"] == "table"]
    points = [(Fraction(h), Fraction(a)) for h, a in rows]
    return sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))


def _s04(q, found) -> Fraction:
    # squares take s^2 and semicircles pi s^2 / 8 of the same s
    return _exact(int(found[1]) * (mpmath.pi / 2 * mpmath.mpf("0.5") ** 2) / mpmath.pi)


def _s05(q, found) -> Fraction:
    points = drawn_curve(SKILL, q, "f")
    inside = [(x, max(y, 0)) for x, y in points if -1e-6 <= x <= 6 + 1e-6]
    total = 0.0
    for (x0, y0), (x1, y1) in zip(inside, inside[1:]):
        total += (x1 - x0) * (y0 * y0 + y0 * y1 + y1 * y1) / 3
    return Fraction(round(total, 1)).limit_denominator(10)


def _s06(q, found) -> int:
    f, volume = function(found[1]), int(found[2])
    b = mpmath.findroot(lambda b: mpmath.quad(lambda x: f(x) ** 2, [0, b]) - volume, 3)
    return settled(b)


def _s07(q, found) -> str:
    f, end = function(found[1]), int(found[2])
    top = f(end)

    def width(y):
        low, high = mpmath.mpf(0), mpmath.mpf(end)
        for _ in range(60):
            middle = (low + high) / 2
            low, high = (middle, high) if f(middle) < y else (low, middle)
        return end - low

    truth = mpmath.quad(lambda y: width(y) ** 2, [0, top])
    (identifier,) = [
        identifier
        for identifier, content in q.options.items()
        if abs(mathread.read_expr(formulas(content)[0])() - truth) < mpmath.mpf("1e-6")
    ]
    return identifier


def _s08(q, found) -> Fraction:
    f, level = function(found[1]), int(found[2])
    meetings = _meetings(f, level)
    reach = meetings[-1]
    # the diameter at height y runs between the two points of the graph
    half = lambda y: mpmath.findroot(  # noqa: E731
        lambda x: f(x) - y, (mpmath.mpf(0), reach + 1), solver="bisect"
    )
    area = lambda y: mpmath.pi * half(y) ** 2 / 2  # noqa: E731
    return _exact(mpmath.quad(area, [mpmath.mpf("0.000001"), level]) / mpmath.pi)


def _meetings(f, level) -> list:
    return [x for x, _ in sign_changes(lambda x: f(x) - level, grid(-30, 30, 2400))]


def _height(q, name: str, x) -> float:
    points = drawn_curve(SKILL, q, name)
    (x0, y0), (x1, y1) = next(p for p in zip(points, points[1:]) if p[0][0] <= x <= p[1][0])
    return y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def _s09(q, found) -> Fraction:
    at = int(found[3])
    if not int(found[1]) <= at <= int(found[2]):
        raise ValueError("outside the base")
    return Fraction(round((_height(q, "f", at) - _height(q, "g", at)) ** 2, 1)).limit_denominator(
        10
    )


def _s10(q, found) -> str:
    a, b = int(found[1]), int(found[2])
    truth = mpmath.quad(lambda x: function(found[3])(x) ** 2, [a, b])
    base = (
        r"The region between \\\(y = (.+?)\\\) and the \\\(x\\\)-axis for "
        r"\\\((-?\d+) \\le x \\le (-?\d+)\\\)\."
    )
    right = []
    for identifier, content in q.options.items():
        side, low, high = re.fullmatch(base, plain_text(content)).groups()
        f = function(side)
        if abs(mpmath.quad(lambda x: f(x) ** 2, [int(low), int(high)]) - truth) < 1e-7:
            right.append(identifier)
    (identifier,) = right
    return identifier


def _s11(q, found) -> Fraction:
    (table,) = [block for block in q.stem if block["type"] == "table"]
    rows = [[int(cell) for cell in row] for row in table["rows"]]
    if (rows[0][0], rows[-1][0]) != (int(found[1]), int(found[2])):
        raise ValueError("the table does not span the interval")
    return sum(Fraction(x1 - x0, 2) * (w0**2 + w1**2) for (x0, w0), (x1, w1) in zip(rows, rows[1:]))


def _s13(q, found) -> Fraction:
    a, b = int(found[1]), int(found[2])
    steps = 2000
    width = (b - a) / steps
    middles = [a + (i + 0.5) * width for i in range(steps)]
    volume = sum((_height(q, "f", x) - _height(q, "g", x)) ** 2 * width for x in middles)
    return Fraction(round(volume, 2)).limit_denominator(100)


def _s14(q, found) -> Fraction:
    upper = drawn_curve(SKILL, q, "f")
    line = drawn_curve(SKILL, q, "g")
    # the parabola x = c y^2 and the line x = m y + d, both read from the drawing
    x, y = upper[-1]
    c = x / y**2
    (x0, y0), (x1, y1) = line[0], line[-1]
    m = (x1 - x0) / (y1 - y0)
    d = x0 - m * y0
    c, m, d = (round(value, 2) for value in (c, m, d))
    root = mpmath.sqrt(m**2 + 4 * c * d)
    low, high = (m - root) / (2 * c), (m + root) / (2 * c)
    return settled(mpmath.quad(lambda t: (m * t + d - c * t**2) ** 2, [low, high]))


def _s16(q, found) -> int:
    volume, taller, wider, longer = (int(found[i]) for i in (1, 2, 3, 4))
    if wider != longer:
        raise ValueError("the second base does not cover the stretched graph")
    return volume * taller**2 * wider


CHECKS = {
    "s02": asked(
        r"The base of a solid is the region between the graph of \(y = §\) and the \(x\)-axis for "
        r"\(§ \le x \le §\). Its cross sections perpendicular to the \(x\)-axis are squares. What "
        r"is its volume?",
        check=_s02,
    ),
    "s03": asked(
        r"The areas of the cross sections of a vase, perpendicular to its axis, are measured at "
        r"the heights in the table.",
        r"Use a trapezoidal sum with the three subintervals in the table to estimate the volume "
        r"of the vase, in cubic centimeters.",
        check=_s03,
    ),
    "s04": asked(
        r"A solid has volume § when its cross sections perpendicular to the \(x\)-axis are squares "
        r"whose sides run across its base. With the same base, the cross sections are semicircles "
        r"with their diameters where those sides were. The volume is now \(k\pi\). What is \(k\)?",
        check=_s04,
    ),
    "s05": asked(
        r"The base of a solid is the shaded region \(R\), and its cross sections perpendicular to "
        r"the \(x\)-axis are squares. What is its volume?",
        check=_s05,
    ),
    "s06": asked(
        r"The base of a solid is the region under \(y = §\) and above the \(x\)-axis for "
        r"\(0 \le x \le b\). Its cross sections perpendicular to the \(x\)-axis are squares, and "
        r"its volume is \(§\). What is \(b\)?",
        check=_s06,
    ),
    "s07": asked(
        r"The base of a solid is the region bounded by \(y = §\), the \(x\)-axis and the line "
        r"\(x = §\). Its cross sections perpendicular to the \(y\)-axis are squares. Which "
        r"integral gives its volume?",
        check=_s07,
    ),
    "s08": asked(
        r"The base of a solid is the region enclosed by \(y = §\) and \(y = §\). Its cross "
        r"sections perpendicular to the \(y\)-axis are semicircles with their diameters in the "
        r"base. The volume is \(k\pi\). What is \(k\)?",
        check=_s08,
    ),
    "s09": asked(
        r"The base of a solid is the region between the graphs of \(f\) and \(g\) for \(§ \le "
        r"x \le §\). Its cross sections perpendicular to the \(x\)-axis are squares. What is "
        r"the area of the cross section at \(x = §\)?",
        check=_s09,
    ),
    "s10": asked(
        r"A solid whose cross sections perpendicular to the \(x\)-axis are squares has volume "
        r"\(\int_{§}^{§} \left(§\right)^{2}\,dx\). Which of these can be the base of the solid?",
        check=_s10,
    ),
    "s11": asked(
        r"The base of a solid has width \(w(x)\), measured perpendicular to the \(x\)-axis. "
        r"Each cross section perpendicular to the \(x\)-axis is a square with one side across "
        r"the base. Use a trapezoidal sum with the three subintervals in the table to "
        r"estimate the volume for \(§ \le x \le §\), in cubic centimeters.",
        check=_s11,
    ),
    "s13": asked(
        r"The base of a solid is the region between the graphs of \(f\) and \(g\) for \(§ \le "
        r"x \le §\). Its cross sections perpendicular to the \(x\)-axis are squares. What is "
        r"its volume?",
        check=_s13,
    ),
    "s14": asked(
        r"The base of a solid is the region enclosed by the two graphs shown. Its cross "
        r"sections perpendicular to the \(y\)-axis are squares. What is its volume?",
        check=_s14,
    ),
    "s16": asked(
        r"The function \(f\) is positive. The base of a solid is the region under \(y = "
        r"f(x)\) for \(0 \le x \le b\), its cross sections perpendicular to the \(x\)-axis "
        r"are squares, and its volume is §. A second solid is built the same way on the "
        r"region under \(y = §f\left(\frac{x}{§}\right)\) for \(0 \le x \le §b\). What is its "
        r"volume?",
        check=_s16,
    ),
}
