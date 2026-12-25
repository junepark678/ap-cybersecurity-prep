r"""Area and volume.

``t1`` is about flat figures: the area or perimeter of a rectangle and the area of a triangle
(easy); a perimeter from an area and one side, and a side that is given by how it compares with
the other (medium); the area of a border, and areas and volumes of similar solids (hard). ``t2``
is about solids: the volume of a box or a cylinder (easy); an edge from a surface area, a cone,
sphere or pyramid with its formula printed, and which expression gives a measure of a cylinder
(medium); how high poured water rises, and how many whole cubes fit in a box (hard).

``draw`` multiplies out from the lengths it chose. The solvers read the printed sentences and go the
other way: they count unit squares and cubes, try each whole length in turn, or halve an interval
until the printed facts hold.
"""

from __future__ import annotations

import math as _m
import re
from fractions import Fraction
from random import Random

from apcy.trainer import distract
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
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
    typed,
    walk,
)
from apcy.trainer.templates.sat_math._measure import match as _match
from apcy.trainer.templates.sat_math._measure import number as _f
from apcy.trainer.templates.sat_math._measure import tex as _d

SKILL = "sat-m-gt-01"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# -- t1, easy: a rectangle and a triangle ------------------------------------------

# (the thing, the unit, its plural)
FLATS = (
    ("garden bed", "meter", "meters"),
    ("tabletop", "foot", "feet"),
    ("sheet of card", "inch", "inches"),
    ("wall panel", "foot", "feet"),
    ("patch of turf", "meter", "meters"),
)


def _rectangle(rng: Random) -> Draft:
    thing, unit, units = rng.choice(FLATS)
    long, short = sorted(rng.sample(range(3, 25), 2), reverse=True)
    area, around = long * short, 2 * (long + short)
    if area == around:
        raise Reject("two different measures")
    ask_area = rng.random() < 0.5
    story = f"A rectangular {thing} is {long} {units} long and {short} {units} wide."
    question = (
        f"What is its area, in square {units}?"
        if ask_area
        else f"What is its perimeter, in {units}?"
    )
    slips = [
        (
            around if ask_area else area,
            f"This is the {'perimeter, the distance around' if ask_area else 'area'}.",
            "wrong-measure",
        ),
        (
            long + short,
            "The sides were added. An area multiplies them."
            if ask_area
            else "This adds one length and one width. The distance around has two of each.",
            "wrong-measure",
        ),
    ]
    if not ask_area:
        slips.append((2 * long + short, "This adds only three of the four sides.", None))
    steps = (
        [paragraph("Area is length times width:"), math(rf"{long} \cdot {short} = {area}", True)]
        if ask_area
        else [
            paragraph("Go around once: two lengths and two widths."),
            math(rf"2({long} + {short}) = {around}", display=True),
        ]
    )
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(area if ask_area else around, slips),
        explanation=steps,
        identity=f"rectangle {long} {short} {ask_area}",
    )


def _triangle(rng: Random) -> Draft:
    unit = rng.choice(("centimeters", "inches", "feet", "meters"))
    base, height = rng.randint(4, 30), rng.randint(3, 24)
    if base * height % 2:
        raise Reject("a whole area")
    area = base * height // 2
    story = f"A triangle has a base of {base} {unit} and a height of {height} {unit}."
    question = f"What is its area, in square {unit}?"
    slips = [
        (
            base * height,
            "This is the area of the rectangle around the triangle. The triangle is half of it.",
            "missing-part",
        ),
        (
            Fraction(base + height, 2),
            "The base and height were added, not multiplied.",
            "wrong-measure",
        ),
        (Fraction(area, 2), "The half was taken twice.", "missing-part"),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(area, slips),
        explanation=[
            paragraph("A triangle is half its base times its height:"),
            math(rf"\frac{{1}}{{2}} \cdot {base} \cdot {height} = {area}", display=True),
        ],
        identity=f"triangle {base} {height}",
    )


# -- t1, medium: a side found first ------------------------------------------------


def _perimeter_from(rng: Random) -> Draft:
    thing, unit, units = rng.choice(FLATS)
    long, short = rng.randint(6, 24), rng.randint(3, 18)
    if long == short:
        raise Reject("not a square")
    area = long * short
    story = (
        f"A rectangular {thing} has an area of {area} square {units}, and one side is {long} "
        f"{units} long."
    )
    question = f"What is its perimeter, in {units}?"
    key = 2 * (long + short)
    slips = [
        (short, "This is the other side. The perimeter goes all the way around.", "wrong-measure"),
        (
            long + short,
            "This adds one side of each length. There are two of each.",
            "wrong-measure",
        ),
        (
            2 * area,
            f"The other side is {area} divided by {long}, not {area} minus {long}.",
            "wrong-measure",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The other side is {area} divided by {long}, which is {short}:"),
            math(rf"2({long} + {short}) = {key}", display=True),
        ],
        identity=f"perimeter {long} {short}",
    )


def _compared_side(rng: Random) -> Draft:
    thing, unit, units = rng.choice(FLATS)
    short, more = rng.randint(3, 16), rng.randint(2, 9)
    long = short + more
    area = short * long
    ask = rng.choice(("width", "length", "perimeter"))
    story = (
        f"The length of a rectangular {thing} is {more} {units} more than its width. Its area is "
        f"{area} square {units}."
    )
    question = (
        f"What is its perimeter, in {units}?"
        if ask == "perimeter"
        else f"What is its {ask}, in {units}?"
    )
    key = {"width": short, "length": long, "perimeter": 2 * (short + long)}[ask]
    slips = [
        (
            {"width": long, "length": short, "perimeter": short + long}[ask],
            "This is the length, not the width."
            if ask == "width"
            else "This is the width, not the length."
            if ask == "length"
            else "This adds one side of each kind. There are two of each.",
            "wrong-measure",
        ),
        (
            {
                "width": Fraction(area, more),
                "length": Fraction(area, more) + more,
                "perimeter": 2 * (Fraction(area, more) + more),
            }[ask],
            f"{area} was divided by {more}. {more} is the difference of the sides, not a side.",
            "wrong-measure",
        ),
        (
            {
                "width": Fraction(area - more, 2),
                "length": Fraction(area + more, 2),
                "perimeter": 2 * area,
            }[ask],
            "This treats the area as if the two sides added to it. They multiply to it.",
            "wrong-measure",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"With width w, the length is w + {more}, and they multiply to {area}:"),
            math(rf"w(w + {more}) = {area}", display=True),
            paragraph(f"The width {short} works: {short} times {long} is {area}."),
        ],
        identity=f"compared {short} {more} {ask}",
    )


# -- t1, hard: a border, and similar solids ----------------------------------------


def _border(rng: Random) -> Draft:
    long, short = rng.randint(14, 40), rng.randint(8, 30)
    width = rng.randint(2, 6)
    if long <= short:
        raise Reject("a longer side")
    thing, what = rng.choice(
        (("photograph", "frame"), ("garden", "path"), ("rug", "strip of bare floor"))
    )
    unit = "centimeters" if thing == "photograph" else "feet"
    around = f"is surrounded by a {what} that is {width} {unit} wide on every side."
    story = f"A rectangular {thing} measuring {long} by {short} {unit} {around}"
    question = f"What is the area of the {what}, in square {unit}?"
    outer = (long + 2 * width) * (short + 2 * width)
    key = outer - long * short
    slips = [
        (
            (long + width) * (short + width) - long * short,
            "The width was added once to each side. The border is on both sides.",
            "missing-part",
        ),
        (
            2 * width * (long + short),
            "This leaves out the four corner squares.",
            "missing-part",
        ),
        (
            outer,
            f"This is the area of the {thing} and the {what} together.",
            "wrong-measure",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                f"The outer rectangle measures {long + 2 * width} by {short + 2 * width}. Take "
                "away the inner one:"
            ),
            math(
                rf"{long + 2 * width} \cdot {short + 2 * width} - {long} \cdot {short} = {key}",
                display=True,
            ),
        ],
        identity=f"border {long} {short} {width}",
    )


def _could_be(area, volume) -> bool:
    """A box, a bottle or a pyramid needs more surface for its volume than a ball does (about
    113 for area cubed over volume squared), and a cube already needs 216."""
    return 300 * volume**2 <= area**3 <= 4000 * volume**2


def _power(k: Fraction, times: int) -> str:
    shown = _d(k)
    return rf"\left({shown}\right)^{times}" if "frac" in shown else f"{shown}^{times}"


def _similar(rng: Random) -> Draft:
    solids = rng.choice(("boxes", "bottles", "vases", "pyramids"))
    small, large = rng.choice(((2, 3), (1, 2), (3, 4), (2, 5), (1, 3), (3, 5)))
    unit_volume = rng.randint(1, 12)
    unit_area = rng.randint(6, 60)
    ask_area = rng.random() < 0.5
    v1, v2 = unit_volume * small**3, unit_volume * large**3
    a1, a2 = unit_area * small**2, unit_area * large**2
    if v2 >= 100_000 or a2 >= 100_000:
        raise Reject("numbers that fit")
    k = Fraction(large, small)
    if not _could_be(a1, v1):
        raise Reject("no solid has so little surface for its volume, or so much")
    if ask_area:
        story = (
            f"Two similar {solids} have volumes of {v1:,} and {v2:,} cubic centimeters. The "
            f"surface area of the smaller one is {a1:,} square centimeters."
        )
        question = "What is the surface area of the larger one, in square centimeters?"
        key = a2
        slips = [
            (
                a1 * Fraction(v2, v1),
                "This scales the area by the ratio of volumes. Find the ratio of lengths first.",
                "wrong-scaling",
            ),
            (
                a1 * k,
                "This scales the area like a length. An area takes the factor twice.",
                "wrong-scaling",
            ),
            (
                a1 + v2 - v1,
                "The difference of the volumes was added. Similar solids differ by a factor.",
                "wrong-scaling",
            ),
        ]
        steps = [
            paragraph(
                f"Volumes are in the ratio {v2} to {v1}, so lengths are in its cube root, "
                f"{_d(k)}. Areas take that factor twice:"
            ),
            math(rf"{a1} \cdot {_power(k, 2)} = {a2}", display=True),
        ]
    else:
        story = (
            f"Two similar {solids} have surface areas of {a1:,} and {a2:,} square centimeters. "
            f"The volume of the smaller one is {v1:,} cubic centimeters."
        )
        question = "What is the volume of the larger one, in cubic centimeters?"
        key = v2
        slips = [
            (
                v1 * Fraction(a2, a1),
                "This scales the volume by the ratio of areas. Find the ratio of lengths first.",
                "wrong-scaling",
            ),
            (
                v1 * k,
                "This scales the volume like a length. A volume takes the factor three times.",
                "wrong-scaling",
            ),
            (
                v1 + a2 - a1,
                "The difference of the areas was added. Similar solids differ by a factor.",
                "wrong-scaling",
            ),
        ]
        steps = [
            paragraph(
                f"Areas are in the ratio {a2} to {a1}, so lengths are in its square root, "
                f"{_d(k)}. Volumes take that factor three times:"
            ),
            math(rf"{v1} \cdot {_power(k, 3)} = {v2}", display=True),
        ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=f"similar {v1} {a1} {a2} {v2} {ask_area}",
    )


T1 = {
    "easy": (_rectangle, _triangle),
    "medium": (_perimeter_from, _compared_side),
    "hard": (_border, _similar),
}


def draw_flat(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2, easy: a box or a cylinder ---------------------------------------------------


# Each thing in its own unit, with the lengths, widths and heights it could have.
BOXES = {
    "fish tank": ("inches", (16, 48), (8, 18), (10, 24)),
    "shipping carton": ("centimeters", (20, 40), (15, 30), (10, 25)),
    "planter": ("inches", (12, 36), (6, 12), (6, 14)),
    "drawer": ("inches", (14, 30), (10, 18), (3, 9)),
}


def _box(rng: Random) -> Draft:
    thing = rng.choice(tuple(BOXES))
    unit, long, wide, high = BOXES[thing]
    a, b, c = rng.randint(*long), rng.randint(*wide), rng.randint(*high)
    if b > a:
        raise Reject("a length at least the width")
    story = (
        f"A {thing} shaped like a rectangular box is {a} {unit} long, {b} {unit} wide, and {c} "
        f"{unit} high."
    )
    question = f"What is its volume, in cubic {unit}?"
    key = a * b * c
    slips = [
        (
            a * b,
            "This is the area of the bottom. Only two of the lengths were multiplied.",
            "wrong-measure",
        ),
        (a + b + c, "The lengths were added. A volume multiplies all three.", "wrong-measure"),
        (
            2 * (a * b + a * c + b * c),
            "This is the surface area, the area of the six faces.",
            "wrong-measure",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[math(rf"{a} \cdot {b} \cdot {c} = {key}", display=True)],
        identity=f"box {a} {b} {c}",
    )


CANS = {
    "can": ("centimeters", (3, 6), (8, 18)),
    "grain silo": ("feet", (6, 15), (20, 60)),
    "vase": ("centimeters", (4, 9), (18, 40)),
    "drum": ("inches", (9, 12), (20, 36)),
}


def _cylinder(rng: Random) -> Draft:
    thing = rng.choice(tuple(CANS))
    unit, radii, heights = CANS[thing]
    r, h = rng.randint(*radii), rng.randint(*heights)
    wide = rng.random() < 0.5
    given = f"a diameter of {2 * r}" if wide else f"a radius of {r}"
    story = (
        f"A {thing} shaped like a cylinder has {given} {unit} and a height of {h} {unit}. Its "
        f"volume is \\(k\\pi\\) cubic {unit}."
    )
    question = "What is the value of \\(k\\)?"
    key = r * r * h
    slips = [
        (
            (2 * r) ** 2 * h if wide else 4 * r * r * h,
            "This squares the diameter, twice the radius. The formula uses the radius.",
            "radius-diameter",
        ),
        (r * h, "The radius was not squared.", "wrong-measure"),
        (2 * r * h, "This is the curved surface, not the volume.", "wrong-measure"),
    ]
    note = [paragraph(f"The radius is half the diameter, {r}.")] if wide else []
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            *note,
            paragraph("The volume of a cylinder is pi times the radius squared times the height:"),
            math(rf"k = {r}^2 \cdot {h} = {key}", display=True),
        ],
        identity=f"cylinder {r} {h} {wide}",
    )


# -- t2, medium: an edge from a surface, a printed formula, which expression ---------


def _edge(rng: Random) -> Draft:
    if rng.random() < 0.5:
        s = rng.randint(3, 15)
        area = 6 * s * s
        unit = rng.choice(("inches", "centimeters"))
        story = f"A cube has a surface area of {area:,} square {unit}."
        question = f"What is the volume of the cube, in cubic {unit}?"
        key = s**3
        slips = [
            (
                s,
                "This is the length of an edge. The question asks for the volume.",
                "wrong-measure",
            ),
            (
                s * s,
                "This is the area of one face. A volume takes the edge three times.",
                "wrong-measure",
            ),
            (
                3 * s,
                "The edge was multiplied by 3. A volume takes it as a factor three times.",
                "wrong-measure",
            ),
        ]
        steps = [
            paragraph(
                f"A cube has 6 equal square faces, so each has area {s * s} and the edge is {s}:"
            ),
            math(rf"{s}^3 = {key}", display=True),
        ]
        ident = f"cube {s}"
    else:
        a = rng.randint(4, 12)
        b, c = rng.randint(3, min(a, 9)), rng.randint(2, 15)
        total = 2 * (a * b + a * c + b * c)
        unit = rng.choice(("inches", "centimeters"))
        story = (
            f"A closed rectangular box is {a} {unit} long and {b} {unit} wide. Its surface area "
            f"is {total:,} square {unit}."
        )
        question = f"What is the height of the box, in {unit}?"
        key = c
        slips = [
            (
                Fraction(total - a * b, 2 * (a + b)),
                "There are two faces of each size. Take away both the top and the bottom.",
                "missing-part",
            ),
            (
                Fraction(total, a * b),
                f"The area was divided by {a * b}, as if it were a volume.",
                "wrong-measure",
            ),
            (2 * c, "The side faces come in two pairs, each counted twice.", "missing-part"),
        ]
        steps = [
            paragraph(
                f"The top and bottom take {2 * a * b}. The four sides have area "
                f"{total - 2 * a * b} and go around a distance of {2 * (a + b)}:"
            ),
            math(rf"\frac{{{total - 2 * a * b}}}{{{2 * (a + b)}}} = {c}", display=True),
        ]
        ident = f"height {a} {b} {c}"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=ident,
    )


SOLIDS = {
    "cone": r"The volume of a cone is \(\frac{1}{3}\pi r^2 h\).",
    "sphere": r"The volume of a sphere is \(\frac{4}{3}\pi r^3\).",
    "pyramid": r"The volume of a pyramid is one third of the area of its base times its height.",
}


def _solid(rng: Random) -> Draft:
    kind = rng.choice(tuple(SOLIDS))
    unit = rng.choice(("inches", "centimeters"))
    if kind == "cone":
        r, h = rng.randint(2, 9), 3 * rng.randint(1, 8)
        story = (
            f"{SOLIDS[kind]} A cone has a radius of {r} {unit} and a height of {h} {unit}. Its "
            f"volume is \\(k\\pi\\) cubic {unit}."
        )
        key = Fraction(r * r * h, 3)
        slips = [
            (r * r * h, "The one third was left out: this is a cylinder.", "missing-part"),
            (Fraction(4 * r * r * h, 3), "The diameter was used as the radius.", "radius-diameter"),
            (Fraction(r * h, 3), "The radius was not squared.", "wrong-measure"),
        ]
        steps = [math(rf"k = \frac{{1}}{{3}} \cdot {r}^2 \cdot {h} = {key}", display=True)]
        ident = f"cone {r} {h}"
    elif kind == "sphere":
        r = rng.choice((3, 6, 9, 12))
        story = (
            f"{SOLIDS[kind]} A ball has a diameter of {2 * r} {unit}. Its volume is \\(k\\pi\\) "
            f"cubic {unit}."
        )
        key = Fraction(4 * r**3, 3)
        slips = [
            (
                Fraction(4 * (2 * r) ** 3, 3),
                "The diameter was used as the radius.",
                "radius-diameter",
            ),
            (4 * r * r, "This is the surface area, with the radius squared.", "wrong-measure"),
            (r**3, "The four thirds was left out.", "missing-part"),
        ]
        steps = [
            paragraph(f"The radius is {r}:"),
            math(rf"k = \frac{{4}}{{3}} \cdot {r}^3 = {key}", display=True),
        ]
        ident = f"sphere {r}"
    else:
        s, h = rng.randint(3, 14), 3 * rng.randint(1, 8)
        story = (
            f"{SOLIDS[kind]} A pyramid has a square base with side {s} {unit} and a height of {h} "
            f"{unit}."
        )
        key = Fraction(s * s * h, 3)
        slips = [
            (s * s * h, "The one third was left out: this is a box.", "missing-part"),
            (Fraction(s * h, 3), "The base is a square, so its side is squared.", "wrong-measure"),
            (
                Fraction(s * s * h, 2),
                "A pyramid is one third of the box, not one half.",
                "missing-part",
            ),
        ]
        steps = [math(rf"\frac{{1}}{{3}} \cdot {s}^2 \cdot {h} = {key}", display=True)]
        ident = f"pyramid {s} {h}"
    question = (
        f"What is the volume, in cubic {unit}?"
        if kind == "pyramid"
        else "What is the value of \\(k\\)?"
    )
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=steps,
        identity=ident,
    )


MEASURES = (
    ("volume", "the volume"),
    ("side", "the area of the curved side"),
    ("base", "the area of one circular end"),
    ("around", "the distance around one circular end"),
)


ROUND = {
    "pipe": ("inches", (3, 9), (24, 96)),
    "storage tank": ("feet", (4, 9), (8, 20)),
    "post": ("inches", (3, 6), (36, 96)),
    "tin": ("centimeters", (3, 9), (5, 20)),
}


def _which_expression(rng: Random) -> Draft:
    thing = rng.choice(tuple(ROUND))
    unit, radii, heights = ROUND[thing]
    r, h = rng.randint(*radii), rng.randint(*heights)
    if h in (r, 2) or 2 * h == r:
        raise Reject("lengths that differ")
    wanted = rng.choice(MEASURES)
    story = (
        f"A {thing} shaped like a cylinder has a radius of {r} {unit} and a height of {h} {unit}."
    )
    question = f"Which expression gives {wanted[1]}?"
    forms = {
        "volume": rf"\pi \cdot {r}^2 \cdot {h}",
        "side": rf"2\pi \cdot {r} \cdot {h}",
        "base": rf"\pi \cdot {r}^2",
        "around": rf"2\pi \cdot {r}",
    }
    notes = {
        "volume": "This is the volume: the area of an end times the height.",
        "side": "This is the curved side: the distance around times the height.",
        "base": "This is the area of one circular end.",
        "around": "This is the distance around a circle.",
    }
    wrong = [
        (forms[name], notes[name], "wrong-measure") for name, _ in MEASURES if name != wanted[0]
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=distract.choices(
            math(forms[wanted[0]]),
            [(math(value), note, trap) for value, note, trap in wrong],
            why=notes[wanted[0]],
            show=lambda block: [block],
        ),
        explanation=[paragraph(notes[wanted[0]]), math(forms[wanted[0]], display=True)],
        identity=f"which {r} {h} {wanted[0]}",
    )


# -- t2, hard: poured water, and cubes in a box ------------------------------------


def _poured(rng: Random) -> Draft:
    if rng.random() < 0.5:
        r1, r2 = rng.sample((2, 3, 4, 5, 6, 8, 10), 2)
        h = rng.randint(3, 40)
        level = Fraction(r1 * r1 * h, r2 * r2)
        story = (
            f"A cylindrical jar with a radius of {r1} centimeters holds water to a depth of {h} "
            f"centimeters. All the water is poured into a second, empty cylindrical jar with a "
            f"radius of {r2} centimeters."
        )
        slips = [
            (
                Fraction(r1 * h, r2),
                "The depth was scaled by the radii. The area of the base goes with the radius "
                "squared.",
                "wrong-scaling",
            ),
            (
                Fraction(r2 * r2 * h, r1 * r1),
                "The ratio is upside down. A wider jar gives a lower depth.",
                "wrong-scaling",
            ),
            (
                h,
                "The same water stands higher or lower in a jar of another width.",
                "wrong-measure",
            ),
        ]
        steps = [
            paragraph(
                "The volume of water stays the same. Each has a factor of pi, which cancels:"
            ),
            math(rf"{r1}^2 \cdot {h} = {r2}^2 \cdot d", display=True),
            math(rf"d = {_d(level)}", display=True),
        ]
        ident = f"cyl {r1} {r2} {h}"
    else:
        a, b = rng.choice((10, 12, 20, 30)), rng.choice((8, 15, 18, 25))
        c, d = rng.choice((5, 6, 10, 15, 24, 40)), rng.choice((4, 6, 9, 10, 12, 20))
        h = rng.randint(3, 20)
        level = Fraction(a * b * h, c * d)
        story = (
            f"A tank with a base of {a} by {b} inches holds water to a depth of {h} inches. The "
            f"water is poured into an empty tank with a base of {c} by {d} inches."
        )
        slips = [
            (
                Fraction(a * h, c),
                "Only one side of the base was compared. Compare the areas of the two bases.",
                "wrong-scaling",
            ),
            (
                Fraction(c * d * h, a * b),
                "The ratio is upside down. A smaller base gives a greater depth.",
                "wrong-scaling",
            ),
            (h, "The same water stands at another depth on another base.", "wrong-measure"),
        ]
        steps = [
            paragraph("The volume of water stays the same:"),
            math(rf"{a} \cdot {b} \cdot {h} = {c} \cdot {d} \cdot D", display=True),
            math(rf"D = {_d(level)}", display=True),
        ]
        ident = f"tank {a} {b} {h} {c} {d}"
    if level == h or (level * 100).denominator != 1 or level > 60 or level < 1:
        raise Reject("a short depth")
    unit = "centimeters" if "cylindrical" in story else "inches"
    question = f"How deep is the water there, in {unit}?"
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(level, slips),
        explanation=steps,
        identity=ident,
    )


def _packed(rng: Random) -> Draft:
    thing = rng.choice(("crate", "carton", "bin"))
    edge = rng.randint(3, 6)
    sides = [edge * rng.randint(2, 6) + rng.randint(0, edge - 1) for _ in range(3)]
    if sum(1 for s in sides if s % edge) < 2:
        raise Reject("some space left over")
    a, b, c = max(sides[:2]), min(sides[:2]), sides[2]
    key = (a // edge) * (b // edge) * (c // edge)
    ratio = a * b * c // edge**3
    if ratio == key or key >= 1000:
        raise Reject("a partial cube matters")
    story = (
        f"A {thing} is {a} inches long, {b} inches wide, and {c} inches high on the inside. It is "
        f"to be filled with cubes whose edges are {edge} inches long. No cube is cut."
    )
    question = f"What is the greatest number of whole cubes that fit in the {thing}?"
    slips = [
        (
            ratio,
            "This divides one volume by the other. Space left along an edge cannot take part of a "
            "cube.",
            None,
        ),
        (
            (a // edge) * (b // edge),
            "This fills only the bottom layer.",
            "wrong-measure",
        ),
        (
            a * b * c // edge,
            "This divides by the edge once. The volume of a cube takes its edge three times.",
            "wrong-scaling",
        ),
    ]
    return Draft(
        stem=[paragraph(story), paragraph(question)],
        answer=typed(key, slips),
        explanation=[
            paragraph("Count how many whole cubes fit along each edge, then multiply:"),
            math(rf"{a // edge} \cdot {b // edge} \cdot {c // edge} = {key}", display=True),
        ],
        identity=f"packed {a} {b} {c} {edge}",
    )


T2 = {
    "easy": (_box, _cylinder),
    "medium": (_edge, _solid, _which_expression),
    "hard": (_poured, _packed),
}


def draw_solids(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ------------------------------------------------------------------------

_FLAT_NAMES = "|".join(t for t, _, _ in FLATS)


def _plural(thing: str) -> str:
    return next(units for t, _, units in FLATS if t == thing)


def _solve_rectangle(story: str, question: str) -> Fraction:
    thing, long, units, short, again = _match(
        rf"A rectangular ({_FLAT_NAMES}) is N (\w+) long and N (\w+) wide\.", story
    ).groups()
    if units != again or units != _plural(thing):
        raise ValueError("another unit")
    long, short = int(long), int(short)
    cells = {(x, y) for x in range(long) for y in range(short)}
    if question == f"What is its area, in square {units}?":
        return Fraction(len(cells))
    if question != f"What is its perimeter, in {units}?":
        raise ValueError("another question")
    edges = sum(
        1
        for x, y in cells
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        if (x + dx, y + dy) not in cells
    )
    return Fraction(edges)


def _solve_triangle(story: str, question: str) -> Fraction:
    base, unit, height, again = _match(
        r"A triangle has a base of N (\w+) and a height of N (\w+)\.", story
    ).groups()
    if unit != again or question != f"What is its area, in square {unit}?":
        raise ValueError("another question")
    base, height = int(base), int(height)
    return exact(walk(lambda a: 2 * a - base * height, 0.0, float(base * height)))


def _solve_perimeter_from(story: str, question: str) -> Fraction:
    thing, area, units, side, again = _match(
        rf"A rectangular ({_FLAT_NAMES}) has an area of N square (\w+), and one side is N (\w+) "
        r"long\.",
        story,
    ).groups()
    if units != again or units != _plural(thing):
        raise ValueError("another unit")
    if question != f"What is its perimeter, in {units}?":
        raise ValueError("another question")
    area, side = _f(area), _f(side)
    other = next(w for w in range(1, int(area) + 1) if w * side == area)
    return Fraction(2 * (side + other))


def _solve_compared_side(story: str, question: str) -> Fraction:
    thing, more, units, area, again = _match(
        rf"The length of a rectangular ({_FLAT_NAMES}) is N (\w+) more than its width\. Its area "
        r"is N square (\w+)\.",
        story,
    ).groups()
    if units != again or units != _plural(thing):
        raise ValueError("another unit")
    more, area = int(more), _f(area)
    (width,) = [w for w in range(1, int(area) + 1) if w * (w + more) == area]
    values = {"width": width, "length": width + more, "perimeter": 4 * width + 2 * more}
    ask = _match(rf"What is its (width|length|perimeter), in {units}\?", question)[1]
    return Fraction(values[ask])


def _solve_border(story: str, question: str) -> Fraction:
    thing, long, short, unit, what, width, again = _match(
        r"A rectangular (photograph|garden|rug) measuring N by N (\w+) is surrounded by a (frame|"
        r"path|strip of bare floor) that is N (\w+) wide on every side\.",
        story,
    ).groups()
    pairs = {"photograph": "frame", "garden": "path", "rug": "strip of bare floor"}
    if unit != again or pairs[thing] != what:
        raise ValueError("another border")
    if question != f"What is the area of the {what}, in square {unit}?":
        raise ValueError("another question")
    long, short, width = int(long), int(short), int(width)
    count = 0
    for x in range(-width, long + width):
        for y in range(-width, short + width):
            if not (0 <= x < long and 0 <= y < short):
                count += 1
    return Fraction(count)


def _solve_similar(story: str, question: str) -> Fraction:
    if found := re.fullmatch(
        r"Two similar (?:boxes|bottles|vases|pyramids) have volumes of ([\d,]+) and ([\d,]+) "
        r"cubic centimeters\. The surface area of the smaller one is ([\d,]+) square "
        r"centimeters\.",
        story,
    ):
        v1, v2, a1 = map(_f, found.groups())
        if not _could_be(a1, v1):
            raise ValueError("no such solid")
        if question != "What is the surface area of the larger one, in square centimeters?":
            raise ValueError("another question")
        factor = walk(lambda k: float(v1) * k**3 - float(v2), 0.0, 100.0)
        return exact(float(a1) * factor**2)
    found = _match(
        r"Two similar (?:boxes|bottles|vases|pyramids) have surface areas of N and N square "
        r"centimeters\. The volume of the smaller one is N cubic centimeters\.",
        story,
    )
    a1, a2, v1 = map(_f, found.groups())
    if not _could_be(a1, v1):
        raise ValueError("no such solid")
    if question != "What is the volume of the larger one, in cubic centimeters?":
        raise ValueError("another question")
    factor = walk(lambda k: float(a1) * k**2 - float(a2), 0.0, 100.0)
    return exact(float(v1) * factor**3)


def _solve_box(story: str, question: str) -> Fraction:
    a, one, b, two, c, three = _match(
        r"A (?:fish tank|shipping carton|planter|drawer) shaped like a rectangular box is N (\w+) "
        r"long, N (\w+) wide, and N (\w+) high\.",
        story,
    ).groups()
    if len({one, two, three}) != 1 or question != f"What is its volume, in cubic {one}?":
        raise ValueError("another unit or question")
    layer = sum(int(a) for _ in range(int(b)))
    return Fraction(sum(layer for _ in range(int(c))))


def _solve_cylinder(story: str, question: str) -> Fraction:
    kind, size, unit, high, again, last = _match(
        r"A (?:can|grain silo|vase|drum) shaped like a cylinder has a (diameter|radius) of N "
        r"(\w+) and a height of N (\w+)\. Its volume is \\\(k\\pi\\\) cubic (\w+)\.",
        story,
    ).groups()
    if not unit == again == last or question != "What is the value of \\(k\\)?":
        raise ValueError("another unit or question")
    radius = Fraction(int(size), 2 if kind == "diameter" else 1)
    return sum((radius * radius for _ in range(int(high))), Fraction(0))


def _solve_edge(story: str, question: str) -> Fraction:
    if found := re.fullmatch(r"A cube has a surface area of ([\d,]+) square (\w+)\.", story):
        area, unit = _f(found[1]), found[2]
        if question != f"What is the volume of the cube, in cubic {unit}?":
            raise ValueError("another question")
        (edge,) = [s for s in range(1, 200) if 6 * s * s == area]
        return Fraction(edge**3)
    a, one, b, two, total, three = _match(
        r"A closed rectangular box is N (\w+) long and N (\w+) wide\. Its surface area is N square "
        r"(\w+)\.",
        story,
    ).groups()
    if len({one, two, three}) != 1 or question != f"What is the height of the box, in {one}?":
        raise ValueError("another unit or question")
    a, b, total = int(a), int(b), _f(total)
    (height,) = [c for c in range(1, 500) if 2 * (a * b + a * c + b * c) == total]
    return Fraction(height)


def _solve_solid(story: str, question: str) -> Fraction:
    cone = re.fullmatch(
        re.escape(SOLIDS["cone"])
        + r" A cone has a radius of (\d+) (\w+) and a height of (\d+) (\w+)\. Its volume is "
        r"\\\(k\\pi\\\) cubic (\w+)\.",
        story,
    )
    ball = re.fullmatch(
        re.escape(SOLIDS["sphere"])
        + r" A ball has a diameter of (\d+) (\w+)\. Its volume is \\\(k\\pi\\\) cubic (\w+)\.",
        story,
    )
    tower = re.fullmatch(
        re.escape(SOLIDS["pyramid"])
        + r" A pyramid has a square base with side (\d+) (\w+) and a height of (\d+) (\w+)\.",
        story,
    )
    if (
        cone
        and len({cone[2], cone[4], cone[5]}) == 1
        and question == "What is the value of \\(k\\)?"
    ):
        return Fraction(int(cone[1]) ** 2 * int(cone[3]), 3)
    if ball and ball[2] == ball[3] and question == "What is the value of \\(k\\)?":
        radius = Fraction(int(ball[1]), 2)
        return 4 * radius * radius * radius / 3
    if tower and tower[2] == tower[4] and question == f"What is the volume, in cubic {tower[2]}?":
        return Fraction(int(tower[1]) ** 2 * int(tower[3]), 3)
    raise ValueError(f"unknown solid: {story!r} {question!r}")


def _solve_which(q: Printed, story: str, question: str) -> list[str]:
    radius, one, height, two = _match(
        r"A (?:pipe|storage tank|post|tin) shaped like a cylinder has a radius of N (\w+) and a "
        r"height of N (\w+)\.",
        story,
    ).groups()
    if one != two:
        raise ValueError("another unit")
    r, h = int(radius), int(height)
    end = _m.pi * r * r
    values = {
        "the volume": end * h,
        "the area of the curved side": 2 * _m.pi * r * h,
        "the area of one circular end": end,
        "the distance around one circular end": 2 * _m.pi * r,
    }
    wanted = _match(r"Which expression gives (.+)\?", question)[1]
    target = values[wanted]

    def holds(tex: str) -> bool:
        parts = re.fullmatch(r"(2)?\\pi \\cdot (\d+)(\^2)?(?: \\cdot (\d+))?", tex)
        if not parts:
            raise ValueError(f"unknown expression: {tex!r}")
        twice, first, squared, second = parts.groups()
        value = (2 if twice else 1) * _m.pi * int(first) ** (2 if squared else 1)
        return abs(value * int(second or 1) - target) < 1e-9

    return exact_options(q, holds)


def _solve_poured(story: str, question: str) -> Fraction:
    if found := re.fullmatch(
        r"A cylindrical jar with a radius of (\d+) centimeters holds water to a depth of (\d+) "
        r"centimeters\. All the water is poured into a second, empty cylindrical jar with a radius "
        r"of (\d+) centimeters\.",
        story,
    ):
        if question != "How deep is the water there, in centimeters?":
            raise ValueError("another question")
        r1, h, r2 = map(int, found.groups())
        return exact(walk(lambda d: r2 * r2 * d - r1 * r1 * h, 0.0, 10_000.0))
    a, b, h, c, d = map(
        int,
        _match(
            r"A tank with a base of N by N inches holds water to a depth of N inches\. The water "
            r"is poured into an empty tank with a base of N by N inches\.",
            story,
        ).groups(),
    )
    if question != "How deep is the water there, in inches?":
        raise ValueError("another question")
    return exact(walk(lambda x: c * d * x - a * b * h, 0.0, 10_000.0))


def _solve_packed(story: str, question: str) -> Fraction:
    thing, a, b, c, edge = _match(
        r"A (crate|carton|bin) is N inches long, N inches wide, and N inches high on the inside\. "
        r"It is to be filled with cubes whose edges are N inches long\. No cube is cut\.",
        story,
    ).groups()
    if question != f"What is the greatest number of whole cubes that fit in the {thing}?":
        raise ValueError("another question")
    edge = int(edge)

    def places(side: str) -> int:
        return len(range(0, int(side) - edge + 1, edge))

    return Fraction(places(a) * places(b) * places(c))


def solve_flat(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if story.startswith("A triangle "):
        return _solve_triangle(story, question)
    if story.startswith("Two similar "):
        return _solve_similar(story, question)
    if " is surrounded by " in story:
        return _solve_border(story, question)
    if story.startswith("The length of "):
        return _solve_compared_side(story, question)
    if " has an area of " in story:
        return _solve_perimeter_from(story, question)
    return _solve_rectangle(story, question)


def solve_solids(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if question.startswith("Which expression"):
        return _solve_which(q, story, question)
    if " is poured into " in story:
        return _solve_poured(story, question)
    if "No cube is cut." in story:
        return _solve_packed(story, question)
    if story.startswith("The volume of a "):
        return _solve_solid(story, question)
    if " surface area " in story:
        return _solve_edge(story, question)
    if " shaped like a rectangular box " in story:
        return _solve_box(story, question)
    return _solve_cylinder(story, question)


# -- hand-written items -------------------------------------------------------------


def _floor(q: Printed) -> str:
    """The area under an L, column by column, from the four lengths the description gives."""
    bottom, right, top, left = map(
        int,
        re.findall(r"is labeled (\d+)", q.stem[0]["long_description"]),
    )
    cells = sum(1 for x in range(bottom) for y in range(left) if x < top or y < right)
    if _asked(q) != "What is the area of the floor, in square feet?":
        raise ValueError("another question")
    return str(cells)


def _asked(q: Printed) -> str:
    return plain_text(q.stem[-1:]).split(". ")[-1]


def _printed(q: Printed) -> str:
    return plain_text(q.stem)


def _fence(q: Printed) -> str:
    long, wide, gate = map(
        int,
        _match(
            r"A rectangular yard is N feet long and N feet wide\. A fence goes all the way around "
            r"it except for one gate that is N feet wide\. How many feet of fence are there\?",
            _printed(q).replace("\n", " "),
        ).groups(),
    )
    return str(sum((long, wide, long, wide)) - gate)


def _two_cans(q: Printed) -> str:
    text = _printed(q)
    if r"radius \(2r\) and height \(\frac{h}{2}\)" not in text:
        raise ValueError("another can")
    first = _m.pi * 3**2 * 8
    second = _m.pi * 6**2 * 4
    wanted = f"It is {round(second / first)} times as great."
    (found,) = [i for i, content in q.options.items() if plain_text(content) == wanted]
    return found


def _glued(q: Printed) -> str:
    a, b, c, edge = map(
        int,
        re.search(
            r"box (\d+) inches long, (\d+) inches wide, and (\d+) inches high\. A cube with edges "
            r"of (\d+) inches is glued onto the top",
            _printed(q),
        ).groups(),
    )
    if not _asked(q).startswith("What is the surface area"):
        raise ValueError("another question")
    # unit cubes of the solid, and each face that meets no other
    solid = {(x, y, z) for x in range(a) for y in range(b) for z in range(c)}
    solid |= {(x, y, c + z) for x in range(edge) for y in range(edge) for z in range(edge)}
    steps = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    return str(sum((x + i, y + j, z + k) not in solid for x, y, z in solid for i, j, k in steps))


def _tube(q: Printed) -> str:
    text = _printed(q)
    count = {"Three": 3}[re.search(r"(\w+) balls, each with radius", text)[1]]
    ball = Fraction(4, 3)  # times pi r cubed
    tube = 2 * count  # pi r squared times a height of so many diameters
    return str(count * ball / tube)


def _patio(q: Printed) -> str:
    more, area = map(
        int,
        re.search(
            r"is (\d+) feet more than its width, and its area is (\d+)", _printed(q)
        ).groups(),
    )
    (width,) = [w for w in range(1, area) if w * (w + more) == area]

    def holds(tex: str) -> bool:
        left, right = tex.split("=")
        value = left.replace("2(", "2*(").replace("x(", "x*(").replace("2x", "2*x")
        value = value.replace("3x", "3*x").replace("x", str(width))
        return eval(value, {"__builtins__": {}}) == int(right)  # noqa: S307

    (found,) = exact_options(q, holds)
    return found


def _stretched(q: Printed) -> str:
    up, down = map(
        int,
        re.search(r"length (\d+)% greater and its width (\d+)% smaller", _printed(q)).groups(),
    )
    old = 100 * 100
    new = (100 + up) * (100 - down)
    return str(Fraction(100 * new, old))


CHECKS = {
    "s01": _floor,
    "s03": _fence,
    "s04": asks(
        "How does the volume of the second can compare with the volume of the first?",
        _two_cans,
    ),
    "s05": _glued,
    "s06": asks(
        "What fraction of the volume of the tube do the balls take up?",
        _tube,
    ),
    "s07": asks(
        r"Which equation can be used to find the width \(x\), in feet?",
        _patio,
    ),
    "s08": asks(
        "The area of the new rectangle is what percent of the area of the old one?",
        _stretched,
    ),
}


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_flat,
        solve_flat,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_solids,
        solve_solids,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
