r"""Circles.

``t1`` is about circles in the plane: the radius, diameter or center read off an equation (easy);
the equation from a center with a radius or a point (medium); and the radius after completing the
square, sometimes with a factor on both squares (hard). ``t2`` is about angles and arcs: degrees
and radians (easy); the length of an arc and the area of a sector (medium); and the angle or the
radius that an arc or a sector has (hard).

``draw`` starts from the center and radius, or the angle, it chose. The solvers read the printed
equation as a function of two variables, find its lowest point and walk out to where it is zero,
and measure angles and arcs from the unit circle.
"""

from __future__ import annotations

import math as _m
import re
from fractions import Fraction
from random import Random

from apcy.trainer import distract
from apcy.trainer.mathread import read_expr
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
from apcy.trainer.templates.sat_math._measure import (
    SECONDS,
    asks,
    drawn,
    exact,
    exact_options,
    says,
    typed,
    walk,
)
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import tex as _d

SKILL = "sat-m-gt-04"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# -- equations as they are printed ---------------------------------------------------


def _part(letter: str, shift: int) -> str:
    """``(x - 3)^2``, ``(x + 4)^2`` or ``x^2``."""
    if shift == 0:
        return f"{letter}^2"
    return f"({letter} {'-' if shift > 0 else '+'} {abs(shift)})^2"


def _circle(h: int, k: int, right) -> str:
    return f"{_part('x', h)} + {_part('y', k)} = {right}"


def _point(x: int, y: int) -> str:
    return f"({x}, {y})"


def _center(rng: Random) -> tuple[int, int]:
    """Signs that differ, and now and then a coordinate that is zero."""
    h, k = rng.randint(1, 9), rng.randint(1, 9)
    if h == k:
        raise Reject("two different coordinates")
    h, k = h * rng.choice((1, -1)), k * rng.choice((1, -1))
    zero = rng.random()
    if zero < 0.12:
        h = 0
    elif zero < 0.24:
        k = 0
    return h, k


def _plane(equation: str) -> str:
    return rf"In the \(xy\)-plane, a circle has equation \({equation}\)."


# -- t1, easy: read the equation -----------------------------------------------------


def _size(rng: Random) -> Draft:
    h, k = _center(rng)
    r = rng.randint(2, 12)
    ask = rng.choice(("radius", "diameter"))
    key = r if ask == "radius" else 2 * r
    other = 2 * r if ask == "radius" else r
    slips = [
        (r * r, "The right side is the radius squared. Take its square root.", "radius-mixed"),
        (
            other,
            f"This is the {'diameter' if ask == 'radius' else 'radius'}, not the {ask}.",
            "radius-mixed",
        ),
        (
            Fraction(r * r, 2),
            "The right side was halved. The radius is its square root.",
            "radius-mixed",
        ),
    ]
    return Draft(
        stem=[
            paragraph(_plane(_circle(h, k, r * r))),
            paragraph(f"What is the {ask} of the circle?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"The right side is the radius squared, so the radius is {r}."
                + ("" if ask == "radius" else f" The diameter is twice that, {key}.")
            ),
            math(rf"\sqrt{{{r * r}}} = {r}", display=True),
        ],
        identity=f"size {h} {k} {r} {ask}",
    )


def _middle(rng: Random) -> Draft:
    h, k = _center(rng)
    r = rng.randint(2, 12)
    wrong = [
        (
            _point(-h, -k),
            "The signs were not turned around. (x - h) puts the center at h.",
            "sign-flipped",
        ),
        (_point(k, h), "The coordinates are the wrong way round.", "sign-flipped"),
        (_point(-k, -h), "The signs and the order are both wrong.", "sign-flipped"),
    ]
    why = "(x - h) squared and (y - k) squared put the center at (h, k)."
    return Draft(
        stem=[
            paragraph(_plane(_circle(h, k, r * r))),
            paragraph("What are the coordinates of the center of the circle?"),
        ],
        answer=distract.choices(
            math(_point(h, k)),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=why,
            show=lambda block: [block],
        ),
        explanation=[paragraph(why), math(_point(h, k), display=True)],
        identity=f"center {h} {k} {r}",
    )


# -- t1, medium: write the equation --------------------------------------------------


# the numbers under the root or squared: the same for both, so the right sides of the options do
# not tell which was given
ROOTS = (2, 3, 5, 6, 7, 10, 11, 13)


def _write_radius(rng: Random) -> Draft:
    """Signs right or turned, and the radius squared or not. A radius under a root makes the
    squared number the smaller one, so neither is the larger in every draw."""
    h, k = _center(rng)
    if rng.random() < 0.5:
        r = rng.choice(ROOTS)
        shown, right, other = str(r), r * r, r
        missed = "The right side is the radius squared, not the radius."
    else:
        n = rng.choice(ROOTS)
        shown, right, other = rf"\sqrt{{{n}}}", n, n * n
        missed = "Squaring the root gives the number under it. This squares it once more."
    story = rf"In the \(xy\)-plane, a circle has center \({_point(h, k)}\) and radius \({shown}\)."
    wrong = [
        (
            _circle(-h, -k, right),
            "The signs are turned: a center at (h, k) gives (x - h).",
            "sign-flipped",
        ),
        (_circle(h, k, other), missed, "radius-mixed"),
        (_circle(-h, -k, other), "The signs and the right side are both wrong.", "sign-flipped"),
    ]
    why = (
        "A center (h, k) and radius r give (x - h) squared plus (y - k) squared equal to r squared."
    )
    return Draft(
        stem=[paragraph(story), paragraph("Which equation represents the circle?")],
        answer=distract.choices(
            math(_circle(h, k, right)),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=why,
            show=lambda block: [block],
        ),
        explanation=[paragraph(why), math(_circle(h, k, right), display=True)],
        identity=f"write {h} {k} {shown}",
    )


def _write_point(rng: Random) -> Draft:
    h, k = _center(rng)
    if rng.random() < 0.5:
        dx, dy, r = rng.choice(((3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17)))
        other = r
        missed = "This is the radius. The right side is the radius squared."
    else:
        # sums of squares 5, 10, 13 and 17, the radii of the triples above
        dx, dy = rng.choice(((1, 2), (1, 3), (2, 3), (1, 4)))
        other = (dx * dx + dy * dy) ** 2
        missed = "The sum of the squares is already the radius squared. This squares it again."
    if rng.random() < 0.5:
        dx, dy = dy, dx
    right = dx * dx + dy * dy
    px, py = h + dx * rng.choice((1, -1)), k + dy * rng.choice((1, -1))
    story = (
        rf"In the \(xy\)-plane, a circle has center \({_point(h, k)}\) and passes through the "
        rf"point \({_point(px, py)}\)."
    )
    wrong = [
        (
            _circle(-h, -k, right),
            "The signs are turned: a center at (h, k) gives (x - h).",
            "sign-flipped",
        ),
        (_circle(h, k, other), missed, "radius-mixed"),
        (_circle(-h, -k, other), "The signs and the right side are both wrong.", "sign-flipped"),
    ]
    why = "The radius squared is the sum of the squared differences from the center to the point."
    return Draft(
        stem=[paragraph(story), paragraph("Which equation represents the circle?")],
        answer=distract.choices(
            math(_circle(h, k, right)),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=why,
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(why),
            math(rf"{dx}^2 + {dy}^2 = {right}", display=True),
            math(_circle(h, k, right), display=True),
        ],
        identity=f"through {h} {k} {px} {py}",
    )


# -- t1, hard: complete the square ---------------------------------------------------


def _term(number: int, letter: str = "") -> str:
    sign = "+" if number > 0 else "-"
    return f" {sign} {abs(number)}{letter}"


def _expanded(rng: Random, factor: int) -> Draft:
    h, k = rng.choice((-1, 1)) * rng.randint(1, 7), rng.choice((-1, 1)) * rng.randint(1, 7)
    r = rng.randint(2, 12)
    constant = r * r - h * h - k * k
    if constant == 0:
        raise Reject("a number on the right")
    lead = "" if factor == 1 else str(factor)
    equation = (
        f"{lead}x^2 + {lead}y^2{_term(-2 * h * factor, 'x')}{_term(-2 * k * factor, 'y')} = "
        f"{constant * factor}"
    )
    ask = rng.choice(("radius", "diameter"))
    key = r if ask == "radius" else 2 * r
    slips = [
        (r * r, "This is the radius squared. Take its square root.", "radius-mixed"),
        (
            2 * r if ask == "radius" else r,
            f"This is the {'diameter' if ask == 'radius' else 'radius'}, not the {ask}.",
            "radius-mixed",
        ),
    ]
    if constant > 0 and _m.isqrt(constant) ** 2 == constant:
        root = _m.isqrt(constant)
        slips.append(
            (
                root if ask == "radius" else 2 * root,
                "The numbers that complete the squares were not added to the right side.",
                "radius-mixed",
            )
        )
    if factor > 1:
        slips.append(
            (
                factor * r * r,
                f"This is {factor} times the radius squared. Divide every term by {factor} "
                "first, then take the root.",
                "radius-mixed",
            )
        )
    steps = [] if factor == 1 else [paragraph(f"Divide every term by {factor} first.")]
    steps += [
        paragraph(f"Complete each square, adding {h * h} and {k * k} to both sides:"),
        math(_circle(h, k, r * r), display=True),
    ]
    if ask == "diameter":
        steps.append(paragraph(f"The radius is {r}, so the diameter is {key}."))
    return Draft(
        stem=[paragraph(_plane(equation)), paragraph(f"What is the {ask} of the circle?")],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"expanded {h} {k} {r} {factor} {ask}",
    )


def _monic(rng: Random) -> Draft:
    return _expanded(rng, 1)


def _factored(rng: Random) -> Draft:
    return _expanded(rng, rng.randint(2, 5))


T1 = {
    "easy": (_size, _middle),
    "medium": (_write_radius, _write_point),
    "hard": (_monic, _factored),
}


def draw_plane(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: degrees and radians ---------------------------------------------------


def _pi(value: Fraction) -> str:
    """A multiple of pi as it is written: 5 pi over 6."""
    top = r"\pi" if value.numerator == 1 else rf"{value.numerator}\pi"
    return top if value.denominator == 1 else rf"\frac{{{top}}}{{{value.denominator}}}"


ANGLES = tuple(d for d in range(15, 360, 15) if d != 180)


def _to_radians(rng: Random) -> Draft:
    degrees = rng.choice(ANGLES)
    key = Fraction(degrees, 180)
    slips = [
        (
            Fraction(degrees, 360),
            "A half turn, 180 degrees, is pi radians, not a whole turn.",
            "angle-rule",
        ),
        (Fraction(180, degrees), "The fraction is upside down.", "angle-rule"),
        (degrees, "The degrees must be divided by 180.", "angle-rule"),
    ]
    return Draft(
        stem=[
            paragraph(rf"An angle measures \({degrees}^\circ\), which is \(k\pi\) radians."),
            paragraph(r"What is the value of \(k\)?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph("180 degrees is pi radians:"),
            math(rf"k = \frac{{{degrees}}}{{180}} = {_d(key)}", display=True),
        ],
        identity=f"to radians {degrees}",
    )


def _to_degrees(rng: Random) -> Draft:
    degrees = rng.choice(ANGLES)
    value = Fraction(degrees, 180)
    slips = [
        (
            value,
            "This is the number that multiplies pi. Turn it into degrees with 180.",
            "angle-rule",
        ),
        (2 * degrees, "A whole turn is 2 pi radians, so pi is 180 degrees, not 360.", "angle-rule"),
        (Fraction(180) / value, "The fraction was turned upside down.", "angle-rule"),
    ]
    return Draft(
        stem=[
            paragraph(rf"An angle measures \({_pi(value)}\) radians."),
            paragraph("What is its measure, in degrees?"),
        ],
        answer=typed(degrees, slips),
        explanation=[
            paragraph("Put 180 degrees for pi:"),
            math(rf"{_d(value)} \cdot 180 = {degrees}", display=True),
        ],
        identity=f"to degrees {degrees}",
    )


# -- t2, medium: the length of an arc and the area of a sector -----------------------


SECTORS = (20, 30, 36, 40, 45, 60, 72, 80, 90, 100, 108, 120, 135, 144, 150, 160, 210, 240, 270)


def _given(rng: Random, r: int) -> tuple[str, bool]:
    wide = rng.random() < 0.4
    return (f"diameter {2 * r}" if wide else f"radius {r}"), wide


def _arc(rng: Random) -> Draft:
    r, angle = rng.randint(2, 18), rng.choice(SECTORS)
    key = Fraction(r * angle, 180)
    if key == 1 or key.denominator > 9 or key >= 100:
        raise Reject("a short answer")
    given, wide = _given(rng, r)
    radians = rng.random() < 0.5
    turned = _pi(Fraction(angle, 180))
    measured = rf"\({turned}\) radians" if radians else rf"\({angle}^\circ\)"
    story = (
        rf"A circle has {given}. An arc of the circle has a central angle of {measured}, "
        r"and the length of the arc is \(k\pi\)."
    )
    sector = (
        Fraction(r * r * angle, 360),
        "This is the area of the sector, which takes the radius squared.",
        "circle-measure-mixed",
    )
    whole = (
        2 * r,
        "This is the whole circumference. The arc is only a part of it.",
        "circle-measure-mixed",
    )
    if radians:
        slips = [
            (
                2 * key,
                "With the angle in radians the arc is the radius times the angle. Nothing else "
                "is multiplied by 2.",
                "angle-rule",
            ),
            (
                key / 2,
                "Half the radius times the angle is not the arc. With the angle in radians the "
                "arc is the radius times the angle.",
                "circle-measure-mixed",
            ),
            (
                Fraction(r * angle, 180 * 180),
                "This divides the radians by 360, which counts degrees. A whole turn is 2 pi "
                "radians.",
                "angle-rule",
            ),
            sector,
            whole,
        ]
        steps = [
            paragraph("With the angle in radians, the arc is the radius times the angle:"),
            math(rf"{r} \cdot {turned} = {_pi(key)}", display=True),
        ]
    else:
        slips = [
            sector,
            whole,
            (
                Fraction(r * angle, 360),
                "The circumference is 2 pi times the radius, not pi times the radius.",
                "radius-mixed",
            ),
        ]
        steps = [
            paragraph(f"The arc is {angle} out of 360 parts of the circumference:"),
            math(rf"\frac{{{angle}}}{{360}} \cdot 2\pi \cdot {r} = {_d(key)}\pi", display=True),
        ]
    if wide:
        slips.insert(0, (2 * key, "The diameter was used where the radius goes.", "radius-mixed"))
        if radians:
            del slips[1]  # the same value
    return Draft(
        stem=[paragraph(story), paragraph(r"What is the value of \(k\)?")],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"arc {r} {angle} {wide} {radians}",
    )


def _sector(rng: Random) -> Draft:
    r, angle = rng.randint(2, 18), rng.choice(SECTORS)
    key = Fraction(r * r * angle, 360)
    if key == 1 or key.denominator > 9 or key >= 500:
        raise Reject("a short answer")
    given, wide = _given(rng, r)
    story = (
        rf"A circle has {given}. A sector of the circle has a central angle of \({angle}^\circ\), "
        r"and the area of the sector is \(k\pi\)."
    )
    slips = [
        (
            Fraction(r * angle, 180),
            "This is the length of the arc, not the area of the sector.",
            "circle-measure-mixed",
        ),
        (
            r * r,
            "This is the area of the whole circle. The sector is a part of it.",
            "circle-measure-mixed",
        ),
        (Fraction(r * r * angle, 180), "A whole turn is 360 degrees, not 180.", "angle-rule"),
    ]
    if wide:
        slips.insert(0, (4 * key, "The diameter was used where the radius goes.", "radius-mixed"))
    return Draft(
        stem=[paragraph(story), paragraph(r"What is the value of \(k\)?")],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The sector is {angle} out of 360 parts of the circle:"),
            math(rf"\frac{{{angle}}}{{360}} \cdot \pi \cdot {r}^2 = {_d(key)}\pi", display=True),
        ],
        identity=f"sector {r} {angle} {wide}",
    )


# -- t2, hard: from the arc or the sector back to the angle or the radius ------------


def _angle_back(rng: Random) -> Draft:
    r, angle = rng.randint(3, 18), rng.choice(SECTORS)
    if rng.random() < 0.5:
        part = Fraction(r * angle, 180)
        kind, thing = "arc", "length"
        slips = [
            (Fraction(part * 90, r), "The circumference is 2 pi times the radius.", "radius-mixed"),
            (
                Fraction(part * 360, r * r),
                "This uses the area of the circle. An arc is part of the circumference.",
                "circle-measure-mixed",
            ),
            (
                Fraction(part, r),
                "This is the angle in radians. The question asks for degrees.",
                "angle-rule",
            ),
        ]
        step = rf"\frac{{x}}{{360}} \cdot 2\pi \cdot {r} = {_d(part)}\pi"
    else:
        part = Fraction(r * r * angle, 360)
        kind, thing = "sector", "area"
        slips = [
            (
                Fraction(part * 180, r),
                "This uses the circumference. A sector is part of the area.",
                "circle-measure-mixed",
            ),
            (Fraction(part * 180, r * r), "A whole turn is 360 degrees, not 180.", "angle-rule"),
            (Fraction(part * 360, r), "The radius was not squared.", "radius-mixed"),
        ]
        step = rf"\frac{{x}}{{360}} \cdot \pi \cdot {r}^2 = {_d(part)}\pi"
    if part.denominator != 1 or not 1 < part < 500:
        raise Reject("a whole number of pi")
    story = (
        rf"A circle has radius {r}. {'An arc' if kind == 'arc' else 'A sector'} of the circle has "
        rf"{thing} \({part}\pi\)."
    )
    return Draft(
        stem=[
            paragraph(story),
            paragraph(f"What is the measure, in degrees, of the central angle of the {kind}?"),
        ],
        answer=typed(angle, slips),
        explanation=[math(step, display=True), math(rf"x = {angle}", display=True)],
        identity=f"angle {kind} {r} {angle}",
    )


def _radius_back(rng: Random) -> Draft:
    r, angle = rng.randint(3, 24), rng.choice(SECTORS)
    if rng.random() < 0.5:
        part = Fraction(r * r * angle, 360)
        kind, thing = "sector", "area"
        slips = [
            (r * r, "This is the radius squared. Take its square root.", "radius-mixed"),
            (2 * r, "This is the diameter, not the radius.", "radius-mixed"),
            (
                part * 180 / angle,
                "This uses the formula for an arc. A sector is part of the area.",
                "circle-measure-mixed",
            ),
        ]
        step = rf"\frac{{{angle}}}{{360}} \cdot \pi r^2 = {_d(part)}\pi"
    else:
        part = Fraction(r * angle, 180)
        kind, thing = "arc", "length"
        slips = [
            (
                2 * r,
                "The circumference is 2 pi times the radius. This is the diameter.",
                "radius-mixed",
            ),
            (
                part,
                "This is the number in the length of the arc. Divide by the arc's share of the "
                "circumference.",
                "circle-measure-mixed",
            ),
        ]
        step = rf"\frac{{{angle}}}{{360}} \cdot 2\pi r = {_d(part)}\pi"
    if part.denominator != 1 or not 1 < part < 500:
        raise Reject("a whole number of pi")
    story = (
        rf"{'An arc' if kind == 'arc' else 'A sector'} of a circle has a central angle of "
        rf"\({angle}^\circ\) and {thing} \({part}\pi\)."
    )
    return Draft(
        stem=[paragraph(story), paragraph("What is the radius of the circle?")],
        answer=typed(r, slips),
        explanation=[math(step, display=True), math(rf"r = {r}", display=True)],
        identity=f"radius {kind} {r} {angle}",
    )


T2 = {
    "easy": (_to_radians, _to_degrees),
    "medium": (_arc, _sector),
    "hard": (_angle_back, _radius_back),
}


def draw_arcs(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers -------------------------------------------------------------------------


def _surface(equation: str):
    """Left side less right side of an equation in x and y."""
    if not re.fullmatch(r"[0-9xy^()+\- ]+=[0-9\- ]+", equation):
        raise ValueError(f"unknown equation: {equation!r}")
    text = re.sub(r"(\d)([xy(])", r"\1*\2", equation).replace("^", "**")
    left, right = text.split("=")
    code = compile(f"({left}) - ({right})", "equation", "eval")
    return lambda x, y: eval(code, {"__builtins__": {}}, {"x": x, "y": y})  # noqa: S307


def _read_circle(equation: str) -> tuple[float, float, float]:
    """The center and radius of the circle: where the surface is lowest, then out to zero."""
    f = _surface(equation)
    base, east, west, north, south = f(0, 0), f(1, 0), f(-1, 0), f(0, 1), f(0, -1)
    square = (east + west) / 2 - base
    if square <= 0 or (north + south) / 2 - base != square or f(1, 1) != east + north - base:
        raise ValueError("not a circle")
    h, k = -(east - west) / (4 * square), -(north - south) / (4 * square)
    radius = walk(lambda t: f(h + t, k), 0.0, 1000.0)
    return h, k, radius


def _signed(point: str) -> tuple[int, int]:
    x, y = re.fullmatch(r"\((-?\d+), (-?\d+)\)", point).groups()
    return int(x), int(y)


def _solve_equation_story(q: Printed, story: str, question: str):
    equation = _match(r"In the \\\(xy\\\)-plane, a circle has equation \\\((.+)\\\)\.", story)[1]
    h, k, radius = _read_circle(equation)
    if question == "What are the coordinates of the center of the circle?":
        return exact_options(q, lambda tex: _m.dist(_signed(tex), (h, k)) < 1e-9)
    size = _match(r"What is the (radius|diameter) of the circle\?", question)[1]
    return exact(radius if size == "radius" else 2 * radius)


def _solve_write(q: Printed, story: str, question: str) -> list[str]:
    if question != "Which equation represents the circle?":
        raise ValueError("another question")
    head = r"In the \\\(xy\\\)-plane, a circle has center \\\((\(-?\d+, -?\d+\))\\\) and "
    if found := re.fullmatch(head + r"radius \\\((\d+|\\sqrt\{\d+\})\\\)\.", story):
        h, k = _signed(found[1])
        root = re.fullmatch(r"\\sqrt\{(\d+)\}", found[2])
        radius = _m.sqrt(int(root[1])) if root else float(found[2])
    else:
        found = _match(head + r"passes through the point \\\((\(-?\d+, -?\d+\))\\\)\.", story)
        h, k = _signed(found[1])
        radius = _m.dist((h, k), _signed(found[2]))
    around = [(h + radius * _m.cos(t), k + radius * _m.sin(t)) for t in (0.3, 1.7, 3.9, 5.2)]

    def holds(tex: str) -> bool:
        f = _surface(tex)
        return all(abs(f(x, y)) < 1e-6 for x, y in around)

    return exact_options(q, holds)


def solve_plane(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if " has equation " in story:
        return _solve_equation_story(q, story, question)
    return _solve_write(q, story, question)


def _solve_radians(story: str, question: str) -> Fraction:
    degrees = _match(
        r"An angle measures \\\((\d+)\^\\circ\\\), which is \\\(k\\pi\\\) radians\.", story
    )[1]
    if question != r"What is the value of \(k\)?":
        raise ValueError("another question")
    return exact(_m.radians(int(degrees)) / _m.pi)


def _solve_degrees(story: str, question: str) -> Fraction:
    found = re.fullmatch(
        r"An angle measures \\\((?:\\frac\{(\d*)\\pi\}\{(\d+)\}|(\d*)\\pi)\\\) radians\.", story
    )
    if not found:
        raise ValueError(f"unknown sentence: {story!r}")
    top, bottom, whole = found.groups()
    if question != "What is its measure, in degrees?":
        raise ValueError("another question")
    if bottom:
        value = int(top or 1) / int(bottom)
    else:
        value = int(whole or 1)
    return exact(_m.degrees(value * _m.pi))


def _solve_part(story: str, question: str) -> Fraction:
    if question != r"What is the value of \(k\)?":
        raise ValueError("another question")
    found = _match(
        r"A circle has (radius|diameter) N\. (An arc|A sector) of the circle has a central angle "
        r"of (\\\(N\^\\circ\\\)|\\\([^()]+\\\) radians), and the (length|area) of the "
        r"(?:arc|sector) is \\\(k\\pi\\\)\.",
        story,
    )
    kind, size, noun = found[1], found[2], found[3]
    angle, thing = found.groups()[3], found.groups()[-1]
    radius = int(size) / (2 if kind == "diameter" else 1)
    if degrees := re.fullmatch(r"\\\((\d+)\^\\circ\\\)", angle):
        theta = _m.radians(int(degrees[1]))
    else:
        turned = re.fullmatch(r"\\\((?:\\frac\{(\d*)\\pi\}\{(\d+)\}|(\d*)\\pi)\\\) radians", angle)
        if not turned:
            raise ValueError(f"unknown angle: {angle!r}")
        top, under, bare = turned.groups()
        theta = _m.pi * (int(top or 1) / int(under) if under else int(bare or 1))
    if (noun, thing) == ("An arc", "length"):
        return exact(radius * theta / _m.pi)
    if (noun, thing) == ("A sector", "area"):
        return exact(radius * radius * theta / 2 / _m.pi)
    raise ValueError("an arc has a length and a sector an area")


def _solve_angle(story: str, question: str) -> Fraction:
    r, noun, thing, part = _match(
        r"A circle has radius N\. (An arc|A sector) of the circle has (length|area) "
        r"\\\(N\\pi\\\)\.",
        story,
    ).groups()
    kind = "arc" if noun == "An arc" else "sector"
    if (noun, thing) not in (("An arc", "length"), ("A sector", "area")) or question != (
        f"What is the measure, in degrees, of the central angle of the {kind}?"
    ):
        raise ValueError("another question")
    r, target = int(r), int(part) * _m.pi

    def gap(x: float) -> float:
        theta = _m.radians(x)
        return (r * theta if kind == "arc" else r * r * theta / 2) - target

    return exact(walk(gap, 0.0, 360.0))


def _solve_radius(story: str, question: str) -> Fraction:
    noun, angle, thing, part = _match(
        r"(An arc|A sector) of a circle has a central angle of \\\(N\^\\circ\\\) and "
        r"(length|area) \\\(N\\pi\\\)\.",
        story,
    ).groups()
    if (noun, thing) not in (("An arc", "length"), ("A sector", "area")):
        raise ValueError("an arc has a length and a sector an area")
    if question != "What is the radius of the circle?":
        raise ValueError("another question")
    theta, target = _m.radians(int(angle)), int(part) * _m.pi

    def gap(r: float) -> float:
        return (r * theta if noun == "An arc" else r * r * theta / 2) - target

    return exact(walk(gap, 0.0, 10_000.0))


def solve_arcs(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if story.startswith("An angle measures"):
        if "which is" in story:
            return _solve_radians(story, question)
        return _solve_degrees(story, question)
    if "central angle of" not in story:
        return _solve_angle(story, question)
    if story.startswith("A circle has"):
        return _solve_part(story, question)
    return _solve_radius(story, question)


# -- hand-written items -------------------------------------------------------------


def _print(q: Printed) -> str:
    return plain_text(q.stem)


def _inscribed(q: Printed) -> str:
    central = int(re.search(r"angle at O labeled (\d+)°", q.stem[0]["long_description"])[1])
    # A and B stand that far apart at the center; measure the angle they make at the top
    half = _m.radians(central / 2)
    a = (-_m.sin(half), -_m.cos(half))
    b = (_m.sin(half), -_m.cos(half))
    c = (0.0, 1.0)
    one, two = _m.atan2(a[1] - c[1], a[0] - c[0]), _m.atan2(b[1] - c[1], b[0] - c[0])
    return str(exact(_m.degrees(abs(one - two))))


def _tangent(q: Printed) -> str:
    at_p = int(re.search(r"angle at P is labeled (\d+)°", q.stem[0]["long_description"])[1])
    o, t = (0.0, 0.0), (0.0, -1.0)
    p = (-1 / _m.tan(_m.radians(at_p)), -1.0)
    to_p = _m.atan2(p[1] - o[1], p[0] - o[0])
    to_t = _m.atan2(t[1] - o[1], t[0] - o[0])
    return str(exact(_m.degrees(abs(to_p - to_t))))


def _pair(text: str) -> tuple[int, int]:
    x, y = re.search(r"\((-?\d+), (-?\d+)\)", text).groups()
    return int(x), int(y)


def _slope(q: Printed) -> str:
    found = re.findall(r"\((-?\d+), (-?\d+)\)", _print(q))
    (h, k), (x, y) = (tuple(map(int, pair)) for pair in found[:2])
    if "tangent to the circle at" not in _print(q):
        raise ValueError("another question")
    # a step along the tangent does not change the distance from the center to first order
    run, rise = y - k, -(x - h)
    return str(Fraction(rise, run))


def _cosine(q: Printed) -> str:
    top, bottom = re.search(r"\\cos \\frac\{(\d+)\\pi\}\{(\d+)\}", _print(q)).groups()
    target = _m.cos(int(top) * _m.pi / int(bottom))

    def holds(tex: str) -> bool:
        sign = -1 if tex.startswith("-") else 1
        body = tex.lstrip("-")
        values = {r"\frac{1}{2}": 0.5, r"\frac{\sqrt{3}}{2}": _m.sqrt(3) / 2}
        return abs(sign * values[body] - target) < 1e-9

    (found,) = exact_options(q, holds)
    return found


def _around(q: Printed, centre, radius: float) -> str:
    points = [(centre[0] + radius * _m.cos(t), centre[1] + radius * _m.sin(t)) for t in (0.4, 2, 4)]

    def holds(tex: str) -> bool:
        f = _surface(tex)
        return all(abs(f(x, y)) < 1e-6 for x, y in points)

    (found,) = exact_options(q, holds)
    return found


def _diameter(q: Printed) -> str:
    found = re.findall(r"\((-?\d+), (-?\d+)\)", _print(q))
    one, two = (tuple(map(int, pair)) for pair in found[:2])
    centre = ((one[0] + two[0]) / 2, (one[1] + two[1]) / 2)
    return _around(q, centre, _m.dist(one, two) / 2)


def _inside(q: Printed) -> str:
    f = _surface(re.search(r"has equation \\\((.+?)\\\)", _print(q))[1])
    if "lies inside the circle" not in _print(q):
        raise ValueError("another question")
    (found,) = exact_options(q, lambda tex: f(*_pair(tex)) < 0)
    return found


def _moved(q: Printed) -> str:
    equation, left, up = re.search(
        r"equation \\\((.+?)\\\) is moved (\d+) units to the left and (\d+) units up", _print(q)
    ).groups()
    h, k, radius = _read_circle(equation)
    return _around(q, (h - int(left), k + int(up)), radius)


def _share(q: Printed) -> str:
    angle = int(re.search(r"central angle of \\\((\d+)\^\\circ\\\)", _print(q))[1])
    return str(exact(_m.radians(angle) / (2 * _m.pi)))


def _area(q: Printed) -> str:
    around = int(re.search(r"circumference of a circle is \\\((\d+)\\pi\\\)", _print(q))[1])
    radius = walk(lambda r: 2 * _m.pi * r - around * _m.pi, 0.0, 10_000.0)
    return str(exact(radius * radius))


def _dot(radius: float, degrees: float) -> tuple[float, float]:
    return radius * _m.cos(_m.radians(degrees)), radius * _m.sin(_m.radians(degrees))


def _between(vertex, one, two) -> float:
    """The angle in degrees at ``vertex`` between the rays to two points."""
    ax, ay, bx, by = one[0] - vertex[0], one[1] - vertex[1], two[0] - vertex[0], two[1] - vertex[1]
    return _m.degrees(abs(_m.atan2(ax * by - ay * bx, ax * bx + ay * by)))


def _choose(q: Printed, holds) -> str:
    (found,) = [ident for ident, content in q.options.items() if holds(content)]
    return found


def _between_lines(q: Printed) -> Fraction:
    """s10: a circle half way between the lines is grown until it reaches both."""
    apart, again = says(
        q,
        "Two parallel lines lie one above the other. A circle between them touches each line at "
        "one point. A dashed segment that joins the two lines at right angles to them is labeled "
        "#.",
        "In the figure, the two lines are parallel, and the circle touches each of them at exactly "
        "one point. The distance between the lines is #. The area of the circle is \\(k\\pi\\). "
        "What is the value of \\(k\\)?",
    )
    if apart != again:
        raise ValueError("two distances")
    half = float(apart) / 2
    radius = walk(lambda r: (half + r) - float(apart), 0.0, float(apart))
    return exact(radius**2)


def _radians_of(q: Printed) -> Fraction:
    """s11: the angle is turned until its arc, measured in small chords, is long enough."""
    arc, radius = says(
        q,
        "An arc of length # lies on a circle of radius #.",
        "What is the measure, in radians, of the central angle of the arc?",
    )

    def length(angle: float) -> float:
        return 100_000 * 2 * float(radius) * _m.sin(angle / 200_000)

    return exact(walk(lambda t: length(t) - float(arc), 0.0, 2 * _m.pi))


def _touching_line(q: Printed) -> str:
    """s12: a line y = v touches the circle when its closest point to the center is on it."""
    first, second = (block["text"] for block in q.stem)
    equation = _match(r"In the \\\(xy\\\)-plane, a circle has equation \\\((.+?)\\\)\.", first)[1]
    if second != "Which of these lines touches the circle at exactly one point?":
        raise ValueError("another question")
    f, (h, _, _) = _surface(equation), _read_circle(equation)

    def holds(content) -> bool:
        height = int(_match(r"y = (-?\d+)", formulas(content)[0])[1])
        return abs(f(h, height)) < 1e-6

    return _choose(q, holds)


def _base_angle(q: Printed) -> Fraction:
    """s13: the two radii are drawn and the angle at A measured."""
    (at_o,) = says(
        q,
        "A circle has center O, and points A and B lie on it. Segments OA, OB and AB are drawn. "
        "The angle at O is labeled #° and the angle at A is labeled x°.",
        "In the figure, \\(O\\) is the center of the circle. What is the value of \\(x\\)?",
    )
    a, b = _dot(1, 270 - float(at_o) / 2), _dot(1, 270 + float(at_o) / 2)
    return exact(_between(a, (0.0, 0.0), b))


def _rolled(q: Printed) -> Fraction:
    """s14: the rim of the wheel as a polygon of many short sides, turn by turn."""
    across, turns = says(
        q,
        "A wheel with a diameter of # centimeters rolls along the ground without slipping and "
        "makes # full turns.",
        "The distance it travels is \\(k\\pi\\) centimeters. What is the value of \\(k\\)?",
    )
    sides = 10_000_000
    one = sides * float(across) * _m.sin(_m.pi / sides)
    return exact(sum(one for _ in range(int(turns))) / _m.pi)


def _diameter_end(q: Printed) -> str:
    """s15: the point of the circle farthest from the given end."""
    h, k, x, y = says(
        q,
        "In the \\(xy\\)-plane, a circle has center \\((#, #)\\), and one end of a diameter of "
        "the circle is the point \\((#, #)\\).",
        "What is the other end of that diameter?",
    )
    radius = _m.hypot(float(x - h), float(y - k))

    def opposite(content) -> bool:
        u, v = (float(read_expr(t)()) for t in formulas(content)[0].strip("()").split(","))
        on_it = abs(_m.hypot(u - float(h), v - float(k)) - radius) < 1e-9
        return on_it and abs(_m.hypot(u - float(x), v - float(y)) - 2 * radius) < 1e-9

    return _choose(q, opposite)


def _semicircle(q: Printed) -> Fraction:
    """s16: C is where the ray from A meets the circle; the angle at B is measured there."""
    (at_a,) = says(
        q,
        "A circle has center O. Segment AB passes through O and joins two points of the circle. "
        "Point C is on the circle, and segments AC and BC are drawn. The angle at A is labeled #° "
        "and the angle at B is labeled x°.",
        "In the figure, \\(AB\\) is a diameter of the circle with center \\(O\\), and \\(C\\) is "
        "on the circle. What is the value of \\(x\\)?",
    )
    a, b = (-1.0, 0.0), (1.0, 0.0)
    ux, uy = _dot(1, float(at_a))
    far = walk(lambda t: (a[0] + t * ux) ** 2 + (t * uy) ** 2 - 1, 0.1, 3.0)
    c = (a[0] + far * ux, far * uy)
    return exact(_between(b, a, c))


def _two_tangents(q: Printed) -> Fraction:
    """s17: the points of contact are where the unit circle meets the circle on OP."""
    (at_p,) = says(
        q,
        "A circle has center O. From point P outside the circle, segments PA and PB touch the "
        "circle at A and at B. Segments OA and OB are drawn. The angle at P between PA and PB is "
        "labeled #° and the angle at O between OA and OB is labeled x°.",
        "In the figure, \\(PA\\) and \\(PB\\) are tangent to the circle with center \\(O\\) at "
        "\\(A\\) and \\(B\\). What is the value of \\(x\\)?",
    )
    far = 1 / _m.sin(_m.radians(float(at_p) / 2))
    x = -1 / far  # where x^2 + y^2 = 1 meets (x + far/2)^2 + y^2 = (far/2)^2
    y = _m.sqrt(1 - x * x)
    return exact(_between((0.0, 0.0), (x, y), (x, -y)))


def _tangent_length(q: Printed) -> Fraction:
    """s18: P is slid along the tangent line until it is as far from O as printed."""
    radius, apart = says(
        q,
        "A circle has center O. Segment PT runs from a point P outside the circle to a point T on "
        "it and touches the circle only at T. Segment OT is labeled #, segment OP is labeled # and "
        "segment PT is labeled x.",
        "In the figure, \\(PT\\) is tangent to the circle with center \\(O\\) at \\(T\\). What "
        "is the value of \\(x\\)?",
    )
    return exact(walk(lambda t: _m.hypot(t, float(radius)) - float(apart), 0.0, float(apart)))


def _short_arc(q: Printed) -> Fraction:
    """s19: the chord is widened until the angle at the top of the circle is the printed one."""
    radius, at_c = says(
        q,
        "A circle has center O, and points A, B and C lie on it, with C on the longer arc between "
        "A and B. Segments OA, OB, CA and CB are drawn. Segment OA is labeled # and the angle at "
        "C is labeled #°.",
        "In the figure, \\(O\\) is the center of the circle. The length of the shorter arc "
        "\\(AB\\) is \\(k\\pi\\). What is the value of \\(k\\)?",
    )
    top = (0.0, 1.0)

    def seen(half: float) -> float:
        return _between(top, _dot(1, 270 - half), _dot(1, 270 + half))

    half = walk(lambda h: seen(h) - float(at_c), 0.01, 179.0)
    return exact(float(radius) * _m.radians(2 * half) / _m.pi)


def _axis_circle(q: Printed) -> str:
    """s20: the lowest point of each circle is found."""
    h, k = says(
        q,
        "In the \\(xy\\)-plane, a circle has center \\((#, #)\\) and is tangent to the "
        "\\(x\\)-axis.",
        "Which equation represents the circle?",
    )

    def holds(content) -> bool:
        at_h, at_k, radius = _read_circle(formulas(content)[0])
        lowest = at_k - radius
        return abs(at_h - h) < 1e-9 and abs(at_k - k) < 1e-9 and abs(lowest) < 1e-6

    return _choose(q, holds)


def _around_square(q: Printed) -> Fraction:
    """s21: the center of the circle through three corners, from two perpendicular bisectors."""
    (side,) = says(
        q,
        "Square ABCD has its four corners on a circle. Side AB is labeled #.",
        "In the figure, the corners of square \\(ABCD\\) lie on a circle. The area of the circle "
        "is \\(k\\pi\\). What is the value of \\(k\\)?",
    )
    b, c = (side, Fraction(0)), (side, side)
    x = b[0] / 2  # the bisector of AB
    y = c[1] / 2  # the bisector of BC
    return x * x + y * y


def _scaled_sector(q: Printed) -> str:
    """s22: a sector of each size is measured."""
    (factor,) = says(
        q,
        "The radius of a sector is multiplied by #, and its central angle is cut in half.",
        "Which statement describes the new sector?",
    )

    def arc(r: float, turn: float) -> float:
        return r * turn

    def area(r: float, turn: float) -> float:
        return r * r * turn / 2

    def holds(content) -> bool:
        times = _match(
            r"Its arc is ([\d.]+) times as long, and its area is ([\d.]+) times as large\.",
            plain_text(content),
        )
        return (
            abs(arc(float(factor), 0.5) / arc(1, 1) - float(times[1])) < 1e-9
            and abs(area(float(factor), 0.5) / area(1, 1) - float(times[2])) < 1e-9
        )

    return _choose(q, holds)


def _cut_off(q: Printed) -> Fraction:
    """s23: a figure with another third tangent is built and its triangle walked round."""
    near, rest = says(
        q,
        "From point P, segments PA and PB touch a circle at A and at B. A third segment CD, with "
        "C on PA and D on PB, touches the circle at E, a point between P and the center. Segment "
        "PC is labeled # and segment CA is labeled #.",
        "In the figure, \\(PA\\), \\(PB\\), and \\(CD\\) are tangent to the circle at "
        "\\(A\\), \\(B\\), and \\(E\\). What is the perimeter of triangle \\(PCD\\)?",
    )
    far = float(near + rest)  # P at tangent length far from a circle of this radius
    half = _m.radians(30)
    radius = far * _m.tan(half)
    p = (-radius / _m.sin(half), 0.0)
    a, b = _dot(radius, 180 - 60), _dot(radius, 180 + 60)

    def cut(end, turn: float) -> tuple[float, float]:
        nx, ny = _dot(1, turn)
        t = (radius - (p[0] * nx + p[1] * ny)) / ((end[0] - p[0]) * nx + (end[1] - p[1]) * ny)
        return p[0] + t * (end[0] - p[0]), p[1] + t * (end[1] - p[1])

    c, d = cut(a, 195), cut(b, 195)
    return exact(_m.dist(p, c) + _m.dist(c, d) + _m.dist(d, p))


def _slanted_touch(q: Printed) -> Fraction:
    """s24: the line is raised until its point closest to the center is on the circle."""
    (square,) = says(
        q,
        "In the \\(xy\\)-plane, the line \\(y = x + k\\), where \\(k\\) is a positive constant, "
        "touches the circle below at exactly one point.",
        "x^{2} + y^{2} = #",
        "What is the value of \\(k\\)?",
    )
    r = _m.sqrt(square)
    return exact(walk(lambda k: _m.hypot(-k / 2, k / 2) - r, 0.0, 2 * r))


def _short_side(q: Printed) -> Fraction:
    """s25: the angle at the point of the short arc is measured."""
    (at_o,) = says(
        q,
        "A circle has center O, and points A, B and C lie on it, with C on the shorter arc "
        "between A and B. Segments OA, OB, CA and CB are drawn. The angle at O is labeled #° and "
        "the angle at C is labeled x°.",
        "In the figure, \\(O\\) is the center of the circle, and \\(C\\) is on the shorter arc "
        "\\(AB\\). What is the value of \\(x\\)?",
    )
    a, b = _dot(1, 270 - float(at_o) / 2), _dot(1, 270 + float(at_o) / 2)
    return exact(_between(_dot(1, 270 + float(at_o) / 7), a, b))


def _three_radii(q: Printed) -> Fraction:
    """s26: the first radius is changed until the other two fill the third side."""
    ab, bc, ca = says(
        q,
        "Circles with centers A, B and C each touch the other two from outside. Segments join the "
        "centers. Segment AB is labeled #, segment BC is labeled # and segment AC is labeled #.",
        "In the figure, each of the three circles touches the other two. What is the radius of "
        "the circle with center \\(A\\)?",
    )

    def left_over(a: float) -> float:
        b, c = float(ab) - a, float(ca) - a  # the radii that reach A's circle along AB and AC
        return float(bc) - (b + c)

    return exact(walk(left_over, 0.0, float(min(ab, ca))))


def _larger_of_two(q: Printed) -> Fraction:
    """s27: the second root of the distance condition, past its lowest point."""
    x, y = says(
        q,
        "In the \\(xy\\)-plane, two circles in the first quadrant each touch both the "
        "\\(x\\)-axis and the \\(y\\)-axis and pass through the point \\((#, #)\\).",
        "What is the radius of the larger of these circles?",
    )

    def gap(r: float) -> float:
        return _m.dist((float(x), float(y)), (r, r)) - r

    return exact(walk(gap, float(x + y), 1000.0))


def _touches_once(q: Printed) -> str:
    """s28: points of the first circle are held against each other one."""
    first, second = (block["text"] for block in q.stem)
    equation = _match(r"In the \\\(xy\\\)-plane, a circle has equation \\\((.+?)\\\)\.", first)[1]
    if second != "Which of these circles touches it at exactly one point?":
        raise ValueError("another question")
    h, k, radius = _read_circle(equation)
    around = [
        (h + radius * _m.cos(i * _m.pi / 180_000), k + radius * _m.sin(i * _m.pi / 180_000))
        for i in range(360_000)
    ]

    def holds(content) -> bool:
        other = _read_circle(formulas(content)[0])
        gaps = [_m.dist(point, other[:2]) - other[2] for point in around]
        low, high = min(gaps), max(gaps)
        return abs(low) < 1e-4 or abs(high) < 1e-4

    return _choose(q, holds)


def _cap_area(q: Printed) -> str:
    """s29: the region is cut into thin triangles."""
    (radius,) = says(
        q,
        "A circle has center O, and points A and B lie on it. Segments OA, OB and AB are drawn, "
        "and the angle at O is marked as a right angle. Segment OA is labeled #.",
        "In the figure, \\(O\\) is the center of the circle and angle \\(AOB\\) is a right angle. "
        "What is the area of the region between chord \\(AB\\) and the shorter arc \\(AB\\)?",
    )
    ring = [_dot(float(radius), 90 * i / 20_000) for i in range(20_001)]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1])) / 2

    return _choose(q, lambda content: abs(float(read_expr(formulas(content)[0])()) - area) < 1e-4)


def _find_constant(q: Printed) -> Fraction:
    """s30: a point that far from the center of the left side is put into the equation."""
    first, second = (block["text"] for block in q.stem)
    left, radius = _match(
        r"In the \\\(xy\\\)-plane, the circle with equation \\\((.+?) = c\\\), where \\\(c\\\) is "
        r"a constant, has a radius of (\d+)\.",
        first,
    ).groups()
    if second != "What is the value of \\(c\\)?":
        raise ValueError("another question")
    f = _surface(f"{left} = 0")
    h = -(f(1, 0) - f(-1, 0)) / 4
    k = -(f(0, 1) - f(0, -1)) / 4
    return exact(f(h + float(radius), k))


def _inside_count(q: Printed) -> Fraction:
    """s31: every integer height is tried."""
    first, second = (block["text"] for block in q.stem)
    equation = _match(r"In the \\\(xy\\\)-plane, a circle has equation \\\((.+?)\\\)\.", first)[1]
    at = _match(
        r"For how many integer values of \\\(k\\\) does the point \\\(\((\d+), k\)\\\) lie inside "
        r"the circle\?",
        second,
    )[1]
    _read_circle(equation)  # refused unless it is a circle's
    f = _surface(equation)
    return Fraction(sum(f(int(at), k) < 0 for k in range(-1000, 1001)))


def _turned(q: Printed) -> str:
    """s32: the point is turned in small steps."""
    start, radius_squared, top, bottom = says(
        q,
        "In the \\(xy\\)-plane, the point \\((#, 0)\\) moves counterclockwise along the circle "
        "\\(x^2 + y^2 = #\\) through an angle of \\(\\frac{#\\pi}{#}\\) radians.",
        "What are the coordinates of the point where it ends?",
    )
    if radius_squared != start * start:
        raise ValueError("the point is not on the circle")
    steps = 1000
    turn = float(top) * _m.pi / float(bottom) / steps
    point = complex(float(start), 0)
    for _ in range(steps):
        point *= complex(_m.cos(turn), _m.sin(turn))

    def holds(content) -> bool:
        found = _match(r"\((.+?), (.+?)\)", formulas(content)[0])
        x, y = (float(read_expr(text)()) for text in found.groups())
        return abs(x - point.real) < 1e-6 and abs(y - point.imag) < 1e-6

    return _choose(q, holds)


def _missing_coordinate(q: Printed) -> Fraction:
    """s33: walk up from the center's height until the point is on the circle."""
    x, h, k, square = says(
        q,
        "In the \\(xy\\)-plane, the point \\((#, k)\\) lies on the circle with equation "
        "\\((x - #)^2 + (y + #)^2 = #\\), and \\(k > 0\\).",
        "What is the value of \\(k\\)?",
    )

    def outside(v: float) -> float:
        return (float(x - h)) ** 2 + (v + float(k)) ** 2 - float(square)

    found = exact(walk(outside, -float(k), 1000.0))
    if found <= 0:
        raise ValueError("no positive value")
    return found


def _sine_past_a_turn(q: Printed) -> Fraction:
    """s34: the point is turned in small steps through the whole angle."""
    over, under = says(
        q,
        "An angle has measure \\(\\theta = \\frac{#\\pi}{#}\\) radians.",
        "What is the value of \\(\\sin \\theta\\)?",
    )
    steps = 3600
    turn = complex(1, 0)
    step = complex(_m.cos(_m.pi / 1800), _m.sin(_m.pi / 1800))
    for _ in range(int(over * steps / 2 / under)):
        turn *= step
    return exact(round(turn.imag, 9))


def _same_value(q: Printed) -> str:
    """s35: every option is worked out."""
    over = says(
        q,
        "Which of the following is equal to \\(\\sin\\left(-\\frac{\\pi}{#}\\right)\\)?",
    )[0]
    wanted = -_m.sin(_m.pi / float(over))
    shape = r"\\(sin|cos)(?:\\left\()?(-?)\\frac\{(\d*)\\pi\}\{(\d+)\}(?:\\right\))?"

    def same(content) -> bool:
        name, sign, up, down = _match(shape, formulas(content)[0]).groups()
        angle = (-1 if sign else 1) * int(up or 1) * _m.pi / int(down)
        return abs(getattr(_m, name)(angle) - wanted) < 1e-9

    return _choose(q, same)


def _chord(q: Printed) -> str:
    """s36: the two ends are placed and the distance between them measured."""
    radius, angle = says(
        q,
        "A circle has center O, and points A and B lie on it. Segments OA, OB and AB are drawn. "
        "Segment OA is labeled # and the angle at O is labeled #°.",
        "In the figure, \\(O\\) is the center of the circle. What is the length of chord \\(AB\\)?",
    )
    length = _m.dist(_dot(float(radius), 0), _dot(float(radius), float(angle)))

    return _choose(q, lambda content: abs(float(read_expr(formulas(content)[0])()) - length) < 1e-9)


CHECKS = {
    "s01": asks(
        r"In the figure, \(O\) is the center of the circle. What is the value of \(x\)?",
        _inscribed,
    ),
    "s02": asks(
        r"In the figure, \(PT\) is tangent to the circle with center \(O\) at point "
        r"\(T\). What is the value of \(x\)?",
        _tangent,
    ),
    "s03": _slope,
    "s04": _cosine,
    "s05": asks(
        "Which equation represents the circle?",
        _diameter,
    ),
    "s06": _inside,
    "s07": asks(
        "Which equation represents the new circle?",
        _moved,
    ),
    "s08": asks(
        "What fraction of the area of the circle is the sector?",
        _share,
    ),
    "s09": asks(
        r"What is the value of \(k\)?",
        _area,
    ),
    "s10": _between_lines,
    "s11": _radians_of,
    "s12": _touching_line,
    "s13": _base_angle,
    "s14": _rolled,
    "s15": _diameter_end,
    "s16": _semicircle,
    "s17": _two_tangents,
    "s18": _tangent_length,
    "s19": _short_arc,
    "s20": _axis_circle,
    "s21": _around_square,
    "s22": _scaled_sector,
    "s23": _cut_off,
    "s24": _slanted_touch,
    "s25": _short_side,
    "s26": _three_radii,
    "s27": _larger_of_two,
    "s28": _touches_once,
    "s29": _cap_area,
    "s30": _find_constant,
    "s31": _inside_count,
    "s32": _turned,
    "s33": _missing_coordinate,
    "s34": _sine_past_a_turn,
    "s35": _same_value,
    "s36": _chord,
}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_plane,
        solve_plane,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_arcs,
        solve_arcs,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
