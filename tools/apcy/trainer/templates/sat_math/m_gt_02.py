r"""Lines, angles and triangles, asked in words.

``t1`` is about angle measures: two crossing lines, a triangle's sum and an isosceles triangle
(easy); parallel lines cut by a third, an exterior angle, and measures given by how they compare
(medium); two isosceles triangles to chase through (hard). ``t2`` is about similar triangles: a side
and an angle from a stated correspondence (easy); a segment parallel to a side, a side it cuts, and
a perimeter (medium); areas, and the part of a side below the segment from its length (hard).

``draw`` starts from the angles or lengths and works the givens out from them. The solvers read the
printed sentences and go another way: they build the figure in coordinates and measure it, walk a
value up until a condition holds, or take a linear condition at two points.
"""

from __future__ import annotations

import math
import re
from fractions import Fraction
from functools import partial
from random import Random

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    formulas,
    paragraph,
    plain_text,
)
from apcy.trainer.template import math as formula
from apcy.trainer.templates.sat_math._measure import SECONDS, drawn, exact_options, typed, walk
from apcy.trainer.templates.sat_math._measure import match as _match_whole

SKILL = "sat-m-gt-02"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line


def _expr(a: int, b: int) -> str:
    return rf"\left({mathwrite.linear(a, b)}\right)^\circ"


def _span(a: int, b: int) -> str:
    return rf"\({_expr(a, b)}\)"


def _deg(value) -> str:
    return rf"\({mathwrite.number(value)}^\circ\)"


ASK_X = r"What is the value of \(x\)?"


# -- t1, easy: crossing lines, and the angles of one triangle ----------------------


def _crossing(rng: Random) -> Draft:
    opposite = rng.random() < 0.5
    a, x = rng.randint(2, 6), rng.randint(6, 30)
    b = rng.choice((1, -1)) * rng.randint(1, 30)
    first = a * x + b
    second = first if opposite else 180 - first
    if not 20 <= first <= 160 or first == 90 or not 20 <= second <= 160:
        raise Reject("two angles that can be drawn")
    where = (
        "two that are opposite each other" if opposite else "two that lie side by side on a line"
    )
    other = 180 - second if opposite else second
    slips = [
        (
            Fraction(other - b, a),
            "These two angles are equal."
            if opposite
            else "Side by side on a line, the two add to 180 degrees. They are not equal.",
            "equal-or-supplementary",
        )
        if opposite
        else (
            Fraction(second - b, a),
            "Side by side on a line, the two add to 180 degrees. They are not equal.",
            "equal-or-supplementary",
        ),
        (first, "This is the measure of the angle with x, not x.", "stops-early"),
        (
            Fraction(second + b if opposite else first + b, a),
            "The constant changed sides without changing its sign.",
            None,
        ),
    ]
    if opposite:
        slips[0] = (
            Fraction(180 - second - b, a),
            "Opposite angles are equal. They do not add to 180 degrees.",
            "equal-or-supplementary",
        )
    rule = "are equal" if opposite else "add to 180 degrees"
    return Draft(
        stem=[
            paragraph(
                f"Two straight lines cross at one point. Of the four angles formed, {where} "
                f"measure {_span(a, b)} and {_deg(second)}."
            ),
            paragraph(ASK_X),
        ],
        answer=typed(x, slips),
        explanation=[
            paragraph(f"Angles in this position {rule}:"),
            formula(
                f"{mathwrite.linear(a, b)} = {second}"
                if opposite
                else f"{mathwrite.linear(a, b)} + {second} = 180",
                display=True,
            ),
            formula(f"{mathwrite.term(a, 'x')} = {first - b}", display=True),
            paragraph(rf"So \(x = {x}\)."),
        ],
    )


def _sum(rng: Random) -> Draft:
    one, two = rng.sample(("P", "Q", "R"), 2)
    third = next(name for name in "PQR" if name not in (one, two))
    p, q = rng.randint(21, 110), rng.randint(21, 110)
    r = 180 - p - q
    if r < 15 or p == q or r in (p, q):
        raise Reject("three different angles")
    slips = [
        (p + q, "This is the sum of the two given angles. Take it from 180.", "stops-early"),
        (360 - p - q, "A triangle's angles add to 180 degrees, not 360.", None),
        (180 - p, "Only one of the two given angles was taken from 180.", None),
        (180 - q, "Only one of the two given angles was taken from 180.", None),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                f"In triangle PQR, angle {one} measures {_deg(p)} and angle {two} measures "
                f"{_deg(q)}."
            ),
            paragraph(f"What is the measure, in degrees, of angle {third}?"),
        ],
        answer=typed(r, slips),
        explanation=[
            paragraph("The three angles of a triangle add to 180 degrees:"),
            formula(f"180 - {p} - {q} = {r}", display=True),
        ],
        identity=f"sum {min(p, q)} {max(p, q)}",
    )


# -- t1, medium: parallel lines, an exterior angle, two equal sides -----------------


def _parallel(rng: Random) -> Draft:
    mixed = rng.random() < 0.5  # one acute and one obtuse angle, or two of one kind
    x = rng.randint(6, 30)
    a, c = rng.sample((2, 3, 4, 5, 6, 7), 2)
    acute = rng.randint(35, 80)
    obtuse = 180 - acute
    kind = rng.choice(("acute", "obtuse"))
    first = acute if mixed else (acute if kind == "acute" else obtuse)
    second = obtuse if mixed else first
    b, d = first - a * x, second - c * x
    if not b or not d or abs(b) > 90 or abs(d) > 120:
        raise Reject("plain constants")
    if mixed:
        where = f"one of the acute angles formed measures {_span(a, b)} and one of the obtuse"
        story = f"{where} angles measures {_span(c, d)}."
    else:
        story = f"two different {kind} angles formed measure {_span(a, b)} and {_span(c, d)}."
    equal = (
        Fraction(d - b, a - c),
        "An acute and an obtuse angle are not equal. They add to 180 degrees.",
        "equal-or-supplementary",
    )
    supplement = (
        Fraction(180 - b - d, a + c),
        f"Two {kind} angles made by parallel lines are equal, not supplementary.",
        "equal-or-supplementary",
    )
    slips = [equal if mixed else supplement]
    slips += [
        (
            first,
            f"This is the measure of the {kind if not mixed else 'acute'} angle, not x.",
            "stops-early",
        ),
        (
            Fraction(180 - b + d, a + c) if mixed else Fraction(d + b, a - c),
            "A constant kept the wrong sign when it moved.",
            None,
        ),
    ]
    condition = (
        f"{mathwrite.linear(a, b)} + {mathwrite.linear(c, d)} = 180"
        if mixed
        else f"{mathwrite.linear(a, b)} = {mathwrite.linear(c, d)}"
    )
    if mixed:
        condition = (
            rf"\left({mathwrite.linear(a, b)}\right) + \left({mathwrite.linear(c, d)}\right) = 180"
        )
    rule = (
        "Every acute angle there adds with every obtuse angle to 180 degrees:"
        if mixed
        else f"All the {kind} angles there are equal:"
    )
    return Draft(
        stem=[
            paragraph(
                f"Lines j and k are parallel, and line t crosses both. Of the angles, {story}"
            ),
            paragraph(ASK_X),
        ],
        answer=typed(x, slips),
        explanation=[
            paragraph(rule),
            formula(condition, display=True),
            paragraph(rf"Solving gives \(x = {x}\)."),
        ],
    )


def _exterior(rng: Random) -> Draft:
    x = rng.randint(5, 25)
    a, c = rng.sample((2, 3, 4, 5, 6, 7), 2)
    if a > c:
        a, c = c, a
    at_a = rng.randint(30, 75)
    at_b = rng.randint(30, 75)
    outside = at_a + at_b
    b, d = at_b - a * x, outside - c * x
    if not b or not d or abs(b) > 90 or abs(d) > 120:
        raise Reject("plain constants")
    slips = [
        (
            Fraction(180 - at_a - b - d, a + c),
            "Angle ACD is outside the triangle. It is not one of its three angles.",
            None,
        ),
        (
            Fraction(d - b, a - c),
            "Angle ACD equals angle A plus angle B, not angle B alone.",
            None,
        ),
        (outside, "This is the measure of angle ACD, not x.", "stops-early"),
        (
            Fraction(at_a + b + d, c - a),
            "A constant changed sides without changing its sign.",
            None,
        ),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                f"In triangle ABC, side BC is extended past C to point D. Angle A measures "
                f"{_deg(at_a)}, angle B measures {_span(a, b)}, and angle ACD measures "
                f"{_span(c, d)}."
            ),
            paragraph(ASK_X),
        ],
        answer=typed(x, slips),
        explanation=[
            paragraph("An exterior angle equals the sum of the two angles away from it:"),
            formula(
                rf"{mathwrite.linear(c, d)} = {at_a} + \left({mathwrite.linear(a, b)}\right)",
                display=True,
            ),
            paragraph(rf"Solving gives \(x = {x}\)."),
        ],
    )


def _isosceles(rng: Random) -> Draft:
    apex = 2 * rng.randint(10, 62)
    base = (180 - apex) // 2
    if apex == 60:
        raise Reject("all three equal")
    from_apex = rng.random() < 0.5
    if from_apex:
        story = f"Angle P measures {_deg(apex)}."
        question = "What is the measure, in degrees, of angle Q?"
        key = base
        slips = [
            (
                180 - apex,
                "This is the sum of angles Q and R. They share it equally.",
                "stops-early",
            ),
            (
                apex,
                "Angle P lies between the equal sides, so it is not one of the equal pair. Q and R "
                "are.",
                "wrong-pair",
            ),
        ]
        work = rf"(180 - {apex}) \div 2 = {base}"
    else:
        story = f"Angle Q measures {_deg(base)}."
        question = "What is the measure, in degrees, of angle P?"
        key = apex
        slips = [
            (base, "Angle P is not one of the two equal angles. Those are Q and R.", "wrong-pair"),
            (180 - base, "Angle R equals angle Q, so both come off 180.", "stops-early"),
            (
                Fraction(180 - base, 2),
                "The given angle is one of the equal pair, not the third.",
                "wrong-pair",
            ),
        ]
        work = rf"180 - 2 \cdot {base} = {apex}"
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(f"In triangle PQR, sides PQ and PR have the same length. {story}"),
            paragraph(question),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph("The angles across from the equal sides, Q and R, are equal."),
            formula(work, display=True),
        ],
    )


# -- t1, hard: two isosceles triangles, or measures by comparison -------------------


def _two_isosceles(rng: Random) -> Draft:
    apex = 2 * rng.randint(9, 27)  # under 60, so that BD = BC puts D between A and C
    base = (180 - apex) // 2
    ask = rng.choice(("ABD", "ADB"))
    key = base - apex if ask == "ABD" else 180 - base
    if ask == "ABD":
        slips = [
            (apex, "This is angle DBC. The question asks for angle ABD.", "stops-early"),
            (base, "This is the whole angle ABC. Angle DBC is part of it.", "stops-early"),
        ]
        tail = [
            paragraph(
                "In triangle BDC, BD = BC, so angle BDC equals angle C and angle DBC is "
                rf"\(180 - 2 \cdot {base} = {apex}\) degrees."
            ),
            paragraph("The rest of angle ABC is what is asked:"),
            formula(rf"{base} - {apex} = {key}", display=True),
        ]
    else:
        slips = [
            (
                base,
                "This is angle BDC. Angle ADB is beside it on line AC.",
                "equal-or-supplementary",
            ),
            (180 - apex, "Angle BDC equals angle C, not angle A.", "wrong-pair"),
            (base - apex, "This is angle ABD, not angle ADB.", "stops-early"),
        ]
        tail = [
            paragraph(
                "BD = BC, so angle BDC equals angle C. Angles ADB and BDC lie side by side on line "
                "AC:"
            ),
            formula(rf"180 - {base} = {key}", display=True),
        ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                "In triangle ABC, AB = AC. Point D lies on side AC, and BD = BC. Angle A "
                f"measures {_deg(apex)}."
            ),
            paragraph(f"What is the measure, in degrees, of angle {ask}?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                "Triangle ABC has two equal sides, so angles ABC and C are each "
                rf"\((180 - {apex}) \div 2 = {base}\) degrees."
            ),
            *tail,
        ],
    )


def _cut(rng: Random) -> Draft:
    b = rng.randint(22, 54)
    c = rng.randint(30, 84)
    part = 180 - 2 * b - c
    if part < 12 or part in (b, c):
        raise Reject("a segment inside the triangle")
    forward = rng.random() < 0.5
    whole = 180 - b - c
    if forward:
        given = f"Angle B measures {_deg(b)} and angle C measures {_deg(c)}."
        question = "What is the measure, in degrees, of angle DAC?"
        key = part
        slips = [
            (
                whole,
                "This is all of angle A. Take away angle BAD, which equals angle B.",
                "stops-early",
            ),
            (
                b,
                "This is angle BAD. The question asks for the other part of angle A.",
                "wrong-pair",
            ),
            (180 - 2 * b, "This is angle BDA. It is not angle DAC.", "wrong-pair"),
            (2 * b, "This is angle ADC, an exterior angle of triangle ABD.", "stops-early"),
        ]
        work = [
            paragraph(
                f"AD = BD, so angle BAD equals angle B, {b} degrees. All of angle A, in "
                "degrees, is:"
            ),
            formula(f"180 - {b} - {c} = {whole}", display=True),
            paragraph("Angle DAC is what is left of it:"),
            formula(f"{whole} - {b} = {part}", display=True),
        ]
    else:
        given = f"Angle B measures {_deg(b)} and angle DAC measures {_deg(part)}."
        question = "What is the measure, in degrees, of angle C?"
        key = c
        slips = [
            (180 - b - part, "Angle BAD was left out. It equals angle B.", "stops-early"),
            (2 * b, "This is angle ADC. Angle C is in triangle ADC with it.", "wrong-pair"),
            (b + part, "This is all of angle A, not angle C.", "stops-early"),
        ]
        work = [
            paragraph(f"AD = BD, so angle BAD equals angle B and angle A is {b + part} degrees."),
            formula(f"180 - {b} - {b + part} = {c}", display=True),
        ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(f"In triangle ABC, point D lies on side BC, and AD = BD. {given}"),
            paragraph(question),
        ],
        answer=typed(key, slips),
        explanation=work,
    )


def _compared(rng: Random) -> Draft:
    k = rng.choice((2, 3, 4))
    q = rng.randint(14, 60)
    more = rng.choice((1, -1)) * rng.randint(4, 60)
    p, r = k * q, q + more
    if p + q + r != 180 or r < 10:
        more = 180 - p - 2 * q
        r = q + more
    if not 4 <= abs(more) <= 90 or r < 10 or p >= 160 or len({p, q, r}) < 3:
        raise Reject("plain comparisons")
    name, inside = rng.choice((("C", r), ("A", p)))
    key = 180 - inside
    than = f"{abs(more)}° {'more' if more > 0 else 'less'} than"
    slips = [
        (
            inside,
            f"This is the angle inside the triangle at {name}. The exterior angle is the rest "
            "of the line.",
            "stops-early",
        ),
        (q, "This is angle B, the value found first.", "stops-early"),
        (
            360 - inside,
            "An exterior angle is measured to the side extended, not all the way round.",
            "equal-or-supplementary",
        ),
        (
            Fraction(180 - p, 1) if name == "C" else Fraction(180 - r, 1),
            "This is the exterior angle at the other vertex.",
            "wrong-pair",
        ),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                f"In triangle ABC, the measure of angle A is {k} times the measure of angle B, "
                f"and angle C measures {than} angle B."
            ),
            paragraph(f"What is the measure, in degrees, of an exterior angle at vertex {name}?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(
                rf"Let angle B measure \(n\) degrees. Then angle A is \({k}n\) and angle C is "
                rf"\(n {'+' if more > 0 else '-'} {abs(more)}\)."
            ),
            formula(rf"n + {k}n + (n {'+' if more > 0 else '-'} {abs(more)}) = 180", display=True),
            paragraph(
                rf"So \(n = {q}\) and angle {name} is {inside} degrees. The exterior angle is:"
            ),
            formula(f"180 - {inside} = {key}", display=True),
        ],
        identity=f"compared {k} {more} {name}",
    )


T1 = {
    "easy": (_crossing, _sum, _isosceles),
    "medium": (_parallel, _exterior, _compared),
    "hard": (_two_isosceles, _cut),
}


def draw_angles(rng: Random, level: str) -> Draft:
    return drawn(T1[level], rng)


# -- t2: similar triangles --------------------------------------------------------

LIKE = "Triangle ABC is similar to triangle DEF, where A, B, and C correspond to D, E, and F."


def _ratio(rng: Random) -> tuple[int, int]:
    m, n = rng.sample(range(2, 8), 2)
    g = math.gcd(m, n)
    return m // g, n // g


def _side(rng: Random) -> Draft:
    m, n = _ratio(rng)
    u, v = rng.sample(range(2, 9), 2)
    ab, bc, de, ef = m * u, m * v, n * u, n * v
    if len({ab, bc, de, ef}) < 4 or max(u, v) >= 3 * min(u, v):
        raise Reject("four different lengths")
    slips = [
        (
            bc + de - ab,
            "AB and DE differ by this much, but BC and EF need not. Similar sides keep one "
            "ratio, not one difference.",
            "scale-misused",
        ),
        (Fraction(bc * ab, de), "The ratio was turned upside down.", "wrong-pair"),
        (
            Fraction(ab * de, bc),
            "Side AB matches DE and side BC matches EF. Keep those pairs.",
            "wrong-pair",
        ),
        (de, "This is DE. The question asks for the side that matches BC.", "wrong-pair"),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(f"{LIKE} AB = {ab}, BC = {bc}, and DE = {de}."),
            paragraph("What is the length of EF?"),
        ],
        answer=typed(ef, slips),
        explanation=[
            paragraph("AB matches DE and BC matches EF, so the two ratios are equal:"),
            formula(rf"\frac{{EF}}{{{bc}}} = \frac{{{de}}}{{{ab}}}", display=True),
            formula(rf"EF = {bc} \cdot {de} \div {ab} = {ef}", display=True),
        ],
        identity=f"side {ab} {bc} {de}",
    )


def _angle(rng: Random) -> Draft:
    """Typed: among four options the key is the one tied to the others, by k or by 180 degrees."""
    k = rng.choice((2, 3))
    c = rng.randint(20, 110)
    a = rng.randint(20, 160 - c)
    b = 180 - a - c
    if len({a, b, c}) < 3:
        raise Reject("three different angles")
    slips = [
        (
            c * k,
            f"The angle was multiplied by {k}. Similar triangles scale sides, not angles.",
            "scale-misused",
        ),
        (
            Fraction(c, k),
            f"The angle was divided by {k}. Similar triangles scale sides, not angles.",
            "scale-misused",
        ),
        (a, "This is angle D. Angle F matches angle C.", "wrong-pair"),
        (b, "This is angle E. Angle F matches angle C.", "wrong-pair"),
        (a + b, "This is the sum of angles A and B. Take it from 180.", "stops-early"),
    ]
    return Draft(
        stem=[
            paragraph(
                f"{LIKE} Angle A measures {_deg(a)}, angle B measures {_deg(b)}, and DE is {k} "
                "times AB."
            ),
            paragraph("What is the measure, in degrees, of angle F?"),
        ],
        answer=typed(c, slips),
        explanation=[
            paragraph("First find angle C in triangle ABC:"),
            formula(f"180 - {a} - {b} = {c}", display=True),
            paragraph("Angle F matches it. The side ratio does not change any angle."),
        ],
        identity=f"angle {min(a, b)} {max(a, b)} {k}",
    )


def _parallel_side(rng: Random) -> Draft:
    ad, db = rng.sample(range(2, 13), 2)
    ab = ad + db
    step = ab // math.gcd(ad, ab)
    t = step * rng.randint(1, 3)
    bc = t
    de = Fraction(bc * ad, ab)
    if de.denominator != 1 or not 6 <= bc <= 60 or bc >= ab + 20:
        raise Reject("whole sides")
    de = int(de)
    find_bc = rng.random() < 0.5
    given = f"DE = {de}" if find_bc else f"BC = {bc}"
    key = bc if find_bc else de
    if find_bc:
        slips = [
            (
                Fraction(de * db, ad),
                "DB is only part of side AB. The whole side AB matches AD.",
                "wrong-pair",
            ),
            (
                Fraction(de * ab, db),
                "AD is the side of the small triangle that matches AB, not DB.",
                "wrong-pair",
            ),
            (
                de + db,
                "The part DB was added. Similar sides keep a ratio, not a difference.",
                "scale-misused",
            ),
            (Fraction(de * ad, ab), "The ratio was turned upside down.", "wrong-pair"),
        ]
        work = rf"BC = {de} \cdot {ab} \div {ad} = {bc}"
    else:
        slips = [
            (
                Fraction(bc * ad, db),
                "DB is only part of side AB. Compare AD with the whole of AB.",
                "wrong-pair",
            ),
            (
                Fraction(bc * db, ab),
                "This uses DB, the part below D, not the side AD.",
                "wrong-pair",
            ),
            (
                bc - db,
                "The part DB was subtracted. Similar sides keep a ratio, not a difference.",
                "scale-misused",
            ),
            (Fraction(bc * ab, ad), "The ratio was turned upside down.", "wrong-pair"),
        ]
        work = rf"DE = {bc} \cdot {ad} \div {ab} = {de}"
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                "In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is "
                f"parallel to BC. AD = {ad}, DB = {db}, and {given}."
            ),
            paragraph(f"What is the length of {'BC' if find_bc else 'DE'}?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph("Triangle ADE is similar to triangle ABC, and the whole side AB is"),
            formula(f"{ad} + {db} = {ab}", display=True),
            formula(work, display=True),
        ],
        identity=f"parallel {ad} {db} {bc} {find_bc}",
    )


def _perimeter(rng: Random) -> Draft:
    sides = sorted(rng.sample(range(3, 14), 3))
    if sides[0] + sides[1] <= sides[2]:
        raise Reject("a real triangle")
    k = rng.choice((2, 3, 4, 5, 6, 7))
    total = sum(sides)
    bigger = total * k
    longest = rng.random() < 0.5
    side = sides[2] if longest else sides[0]
    key = side * k
    if k == side:
        raise Reject("two roles for one number")
    word = "longest" if longest else "shortest"
    slips = [
        (
            side + (bigger - total),
            "The whole difference in perimeters went to one side. Each side "
            "grows by the same factor.",
            "scale-misused",
        ),
        (
            side + Fraction(bigger - total, 3),
            "The difference was shared equally. The sides grow by a factor, not by equal amounts.",
            "scale-misused",
        ),
        (Fraction(bigger, 3), "The perimeter was split into three equal sides.", None),
        ((sides[1]) * k, "This is the middle side of triangle DEF.", "wrong-pair"),
        (
            (sides[0] if longest else sides[2]) * k,
            f"This is the {'shortest' if longest else 'longest'} side of triangle DEF.",
            "wrong-pair",
        ),
    ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                f"Triangle ABC has sides of length {sides[0]}, {sides[1]}, and {sides[2]}. It is "
                f"similar to triangle DEF, which has a perimeter of {bigger}."
            ),
            paragraph(f"What is the length of the {word} side of triangle DEF?"),
        ],
        answer=typed(key, slips),
        explanation=[
            paragraph(f"The perimeter of triangle ABC is {total}, so every length is scaled by"),
            formula(f"{bigger} \\div {total} = {k}", display=True),
            formula(rf"{side} \cdot {k} = {key}", display=True),
        ],
        identity=f"perimeter {sides} {k} {longest}",
    )


def _area(rng: Random) -> Draft:
    m, n = _ratio(rng)
    u = rng.randint(2, 5)
    unit = rng.randint(2, 8)
    ab, de = m * u, n * u
    small, large = m * m * unit, n * n * unit
    if m > n or max(ab, de) > 40 or max(small, large) > 400 or len({ab, de, small, large}) < 4:
        raise Reject("a small triangle first")
    find_area = rng.random() < 0.5
    if find_area:
        story = f"AB = {ab}, DE = {de}, and the area of triangle ABC is {small}."
        question = "What is the area of triangle DEF?"
        key = large
        slips = [
            (
                Fraction(small * de, ab),
                "Area was scaled like a length. It grows by the square of the ratio.",
                "scale-misused",
            ),
            (small + (de - ab), "A difference of lengths was added to an area.", "scale-misused"),
            (Fraction(small * ab * ab, de * de), "The ratio was turned upside down.", "wrong-pair"),
        ]
        work = [
            paragraph(
                rf"Lengths are scaled by \({mathwrite.number(Fraction(n, m))}\), so areas are "
                "scaled by its square:"
            ),
            formula(
                rf"{small} \cdot \left({mathwrite.number(Fraction(n, m))}\right)^{{2}} = {large}",
                display=True,
            ),
        ]
    else:
        story = (
            f"AB = {ab}, the area of triangle ABC is {small}, and the area of "
            f"triangle DEF is {large}."
        )
        question = "What is the length of DE?"
        key = de
        slips = [
            (
                Fraction(ab * large, small),
                "The ratio of the areas was used for a length. A length takes its square root.",
                "scale-misused",
            ),
            (ab + (large - small), "A difference of areas was added to a length.", "scale-misused"),
            (
                Fraction(ab * small, large),
                "The ratio was turned upside down, and not rooted.",
                "wrong-pair",
            ),
        ]
        ratio = Fraction(large, small)
        work = [
            paragraph("The ratio of the areas is the square of the ratio of the sides:"),
            formula(rf"\frac{{{large}}}{{{small}}} = {mathwrite.number(ratio)}", display=True),
            paragraph("Its square root scales the side:"),
            formula(rf"{ab} \cdot {mathwrite.number(Fraction(n, m))} = {de}", display=True),
        ]
    rng.shuffle(slips)
    return Draft(
        stem=[paragraph(f"{LIKE} {story}"), paragraph(question)],
        answer=typed(key, slips),
        explanation=work,
        identity=f"area {ab} {de} {small} {find_area}",
    )


def _lower(rng: Random, by_sides: bool) -> Draft:
    m, n = _ratio(rng)
    if m > n:
        m, n = n, m
    u = rng.randint(2, 6)
    v = rng.randint(2, 7)
    de, bc = m * v, n * v
    ad = m * u
    db = (n - m) * u
    if len({de, bc, ad, db}) < 4 or bc > 40:
        raise Reject("four different lengths")
    if by_sides:
        story = f"DE = {de}, BC = {bc}, and AD = {ad}."
        question = "What is the length of DB?"
        key = db
        slips = [
            (ad * Fraction(bc, de), "This is AB, the whole side. Take away AD.", "wrong-pair"),
            (Fraction(ad * de, bc - de), "The ratio was turned upside down.", "wrong-pair"),
            (
                bc - de,
                "This is BC minus DE. The sides differ by one factor, not by one amount.",
                "scale-misused",
            ),
            (
                ad * Fraction(de, bc),
                "The part above D was multiplied by the ratio the wrong way.",
                "wrong-pair",
            ),
        ]
        work = [
            paragraph("Triangle ADE is similar to triangle ABC, so AB is"),
            formula(rf"{ad} \cdot {bc} \div {de} = {ad + db}", display=True),
            paragraph("and the part below D is what is left:"),
            formula(f"{ad + db} - {ad} = {db}", display=True),
        ]
    else:
        e = rng.randint(2, 6)
        ac, ec = n * e, (n - m) * e
        story = f"AD = {ad}, DB = {db}, and AC = {ac}."
        question = "What is the length of EC?"
        key = ec
        if len({ad, db, ac, ec}) < 4:
            raise Reject("four different lengths")
        slips = [
            (ac - ec, "This is AE, the part above E. The question asks for EC.", "wrong-pair"),
            (
                Fraction(ac * db, ad),
                "DB was compared with AD while AC is the whole side.",
                "wrong-pair",
            ),
            (
                ac - db,
                "The part was taken off by subtraction. The sides are cut in one ratio.",
                "scale-misused",
            ),
            (Fraction(ac * ad, db), "The ratio was turned upside down.", "wrong-pair"),
        ]
        work = [
            paragraph(
                "DE cuts both sides in the same ratio, so EC is the same share of AC as DB "
                "is of AB:"
            ),
            formula(rf"{ac} \cdot {db} \div {ad + db} = {ec}", display=True),
        ]
    rng.shuffle(slips)
    return Draft(
        stem=[
            paragraph(
                "In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is "
                f"parallel to BC. {story}"
            ),
            paragraph(question),
        ],
        answer=typed(key, slips),
        explanation=work,
        identity=f"lower {story}",
    )


def _proportion(rng: Random) -> Draft:
    """The equation for a side, not its length: the whole side against the part above the segment
    or the part below it, either way up. Both pairs hold AB, so neither can be picked by sight."""
    # Whether DB over AD is less than AD over AB decides which option is the smallest or the
    # largest, so each case is drawn as often as the other.
    short = rng.random() < 0.5
    ad, db = rng.choice(
        [
            (a, b)
            for a in range(10, 32)
            for b in range(10, 32)
            if a != b and math.gcd(a, b) == 1 and (b * (a + b) < a * a) == short
        ]
    )
    ab = ad + db
    find_bc = rng.random() < 0.5
    whole_given = rng.random() < 0.5
    other = rng.randint(12, 90)
    if other in (ad, db, ab):
        raise Reject("a length of its own")
    # A whole x under one option only would show the key without the triangles.
    if any(
        other * top % bottom == 0
        for top in (ad, db, ab)
        for bottom in (ad, db, ab)
        if top != bottom
    ):
        raise Reject("an option with a whole answer")
    side = f"AB = {ab}" if whole_given else f"DB = {db}"
    printed = f"DE = {other}" if find_bc else f"BC = {other}"
    asked = "BC" if find_bc else "DE"

    def equation(top: int, bottom: int) -> str:
        return rf"\frac{{x}}{{{other}}} = \frac{{{top}}}{{{bottom}}}"

    right = (ab, ad) if find_bc else (ad, ab)
    part = (ab, db) if find_bc else (db, ab)
    compare = "more" if find_bc else "less"
    wrong = [
        (
            equation(*part),
            "This compares AB with DB. DB is not a side of either triangle: the side that matches "
            "AB is AD.",
            "wrong-pair",
        ),
        (
            equation(*right[::-1]),
            f"One ratio is upside down: {asked} is {'longer' if find_bc else 'shorter'} than "
            f"{'DE' if find_bc else 'BC'}, so the fraction must be {compare} than 1.",
            "wrong-pair",
        ),
        (
            equation(*part[::-1]),
            "This compares DB with AB, and the side that matches AB is AD.",
            "wrong-pair",
        ),
    ]
    return Draft(
        stem=[
            paragraph(
                "In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is "
                f"parallel to BC. AD = {ad}, {side}, and {printed}."
            ),
            paragraph(rf"Which equation can be used to find \(x\), the length of {asked}?"),
        ],
        answer=distract.choices(
            formula(equation(*right)),
            [(formula(value), feedback, trap) for value, feedback, trap in wrong],
            why="Triangle ADE is similar to triangle ABC, and AD matches the whole side AB.",
            show=lambda block: [block],
        ),
        explanation=[
            paragraph(f"Triangle ADE is similar to triangle ABC, AD = {ad}, and AB = {ab}. So:"),
            formula(equation(*right), display=True),
        ],
        identity=f"proportion {ad} {db} {other} {find_bc} {whole_given}",
    )


T2 = {
    "easy": (_side, _angle),
    "medium": (_parallel_side, _perimeter, partial(_lower, by_sides=False), _proportion),
    "hard": (_area, partial(_lower, by_sides=True)),
}


def draw_similar(rng: Random, level: str) -> Draft:
    return drawn(T2[level], rng)


# -- solvers ----------------------------------------------------------------------


def _number(value: float) -> Fraction:
    return Fraction(value).limit_denominator(1000)


def _match(pattern: str, text: str) -> tuple[str, ...]:
    return _match_whole(pattern, text).groups()


def _at(point, angle: float, distance: float = 1.0) -> tuple[float, float]:
    return (point[0] + distance * math.cos(angle), point[1] + distance * math.sin(angle))


def _angle_at(vertex, one, two) -> float:
    """The measure, in degrees, of the angle at ``vertex`` between two other points."""
    first = math.atan2(one[1] - vertex[1], one[0] - vertex[0])
    second = math.atan2(two[1] - vertex[1], two[0] - vertex[0])
    turn = abs(math.degrees(first - second)) % 360
    return min(turn, 360 - turn)


def _meet(p, u: float, q, v: float) -> tuple[float, float]:
    """Where the line through p at angle u meets the line through q at angle v."""
    ax, ay, bx, by = math.cos(u), math.sin(u), math.cos(v), math.sin(v)
    det = ax * by - ay * bx
    s = ((q[0] - p[0]) * by - (q[1] - p[1]) * bx) / det
    return (p[0] + s * ax, p[1] + s * ay)


def _built(at_b: float, at_c: float, base: float = 10.0):
    """A, B, C with BC along the x-axis and the given angles, in degrees, at B and C."""
    if not (at_b > 0 and at_c > 0 and at_b + at_c < 180):
        raise ValueError("no triangle has these angles")
    b, c = (0.0, 0.0), (base, 0.0)
    a = _meet(b, math.radians(at_b), c, math.radians(180 - at_c))
    return a, b, c


def _linear(text: str) -> tuple[Fraction, Fraction]:
    """(slope, constant) of a printed measure such as \\left(3x + 10\\right)^\\circ."""
    expr = mathread.read_expr(text.removesuffix(r"^\circ"))
    at = [expr.exact(x=n) for n in (0, 1, 5)]
    if at[2] - at[0] != 5 * (at[1] - at[0]):
        raise ValueError(f"{text!r} is not linear")
    return at[1] - at[0], at[0]


def _degrees(text: str) -> int:
    return int(re.fullmatch(r"(\d+)\^\\circ", text)[1])


def _solve_crossing(story: str) -> Fraction:
    where, first, second = _match(
        r"Two straight lines cross at one point\. Of the four angles formed, two that (.+?) "
        r"measure \\\((.+?)\\\) and \\\((.+?)\\\)\.",
        story,
    )
    slope, constant = _linear(first)
    value = Fraction(_degrees(second))
    # Two crossing lines in coordinates: one level, one at the printed angle.
    o = (0.0, 0.0)
    given = float(value)
    ray = _at(o, math.radians(given))
    if where == "are opposite each other":
        target = _angle_at(o, _at(o, math.pi), _at(o, math.radians(given) + math.pi))
    elif where == "lie side by side on a line":
        target = _angle_at(o, _at(o, math.pi), ray)
    else:
        raise ValueError(f"unknown position: {where!r}")
    return (_number(target) - constant) / slope


def _solve_parallel(story: str) -> Fraction:
    head = r"Lines j and k are parallel, and line t crosses both\. Of the angles, "
    measure = r"\\\((.+?)\\\)"
    mixed = re.fullmatch(
        head + rf"one of the acute angles formed measures {measure} and one of the obtuse angles "
        rf"measures {measure}\.",
        story,
    )
    if mixed:
        kinds, texts = ("acute", "obtuse"), mixed.groups()
    else:
        kind, *texts = _match(
            head + rf"two different (acute|obtuse) angles formed measure {measure} and "
            rf"{measure}\.",
            story,
        )
        kinds = (kind, kind)
    (a, b), (c, d) = map(_linear, texts)

    def angles(tilt: float) -> dict[str, float]:
        """The measures at the two crossings when t makes this angle with the lines."""
        crossing = [(0.0, 0.0), (1 / math.tan(math.radians(tilt)), 1.0)]
        values = {}
        for point in crossing:
            for side in (0, math.pi):
                value = _angle_at(point, _at(point, side), _at(point, math.radians(tilt)))
                values["acute" if value < 90 else "obtuse"] = value
        return values

    def gap(x: float) -> float:
        first, second = float(a) * x + float(b), float(c) * x + float(d)
        tilt = first if kinds[0] == "acute" else 180 - first
        built = angles(tilt)
        return second - built[kinds[1]]

    values = [
        x
        for x in (Fraction(n, 4) for n in range(1, 401))
        if 0 < a * x + b < 180 and (a * x + b < 90) == (kinds[0] == "acute")
    ]
    low, high = float(values[0]), float(values[-1])
    x = _number(walk(gap, low, high))
    if (c * x + d < 90) != (kinds[1] == "acute"):
        raise ValueError("the second angle is not of the stated kind")
    return x


def _solve_exterior(story: str) -> Fraction:
    at_a, second, third = _match(
        r"In triangle ABC, side BC is extended past C to point D\. Angle A measures "
        r"\\\((.+?)\\\), angle B measures \\\((.+?)\\\), and angle ACD measures \\\((.+?)\\\)\.",
        story,
    )
    alpha = _degrees(at_a)
    (a, b), (c, d) = _linear(second), _linear(third)

    def gap(x: float) -> float:
        at_b = float(a) * x + float(b)
        apex, left, right = _built(at_b, 180 - alpha - at_b)
        beyond = (right[0] + 5, right[1])
        return _angle_at(right, apex, beyond) - (float(c) * x + float(d))

    values = [x for x in (Fraction(n, 4) for n in range(1, 401)) if 0 < a * x + b < 180 - alpha]
    return _number(walk(gap, float(values[0]), float(values[-1])))


def _solve_isosceles(story: str, question: str) -> Fraction:
    name, value = _match(
        r"In triangle PQR, sides PQ and PR have the same length\. Angle (P|Q) measures "
        r"\\\((.+?)\\\)\.",
        story,
    )
    given = _degrees(value)

    def shape(apex: float) -> dict[str, float]:
        p = (0.0, 0.0)
        q = _at(p, math.radians(-90 - apex / 2))
        r = _at(p, math.radians(-90 + apex / 2))
        return {"P": _angle_at(p, q, r), "Q": _angle_at(q, p, r)}

    apex = given if name == "P" else walk(lambda t: given - shape(t)["Q"], 0.5, 179.5)
    (asked,) = _match(r"What is the measure, in degrees, of angle (P|Q)\?", question)
    return _number(shape(apex)[asked])


def _solve_two_isosceles(story: str, question: str) -> Fraction:
    (value,) = _match(
        r"In triangle ABC, AB = AC\. Point D lies on side AC, and BD = BC\. Angle A measures "
        r"\\\((.+?)\\\)\.",
        story,
    )
    half = math.radians(_degrees(value)) / 2
    a = (0.0, 0.0)
    b = (-math.sin(half), -math.cos(half))
    c = (math.sin(half), -math.cos(half))
    bc = math.dist(b, c)

    def on(t: float) -> tuple[float, float]:
        return (t * c[0], t * c[1])

    # The other point of AC at the distance BC from B; C itself is the first. The distance from B
    # is least at the share cos A of AC, and the point wanted lies before it.
    t = walk(lambda s: math.dist(b, on(s)) - bc, 0.0, math.cos(2 * half))
    d = on(t)
    (asked,) = _match(r"What is the measure, in degrees, of angle (ABD|ADB)\?", question)
    return _number(_angle_at(b, a, d) if asked == "ABD" else _angle_at(d, a, b))


def _solve_cut(story: str, question: str) -> Fraction:
    name, first, other, second = _match(
        r"In triangle ABC, point D lies on side BC, and AD = BD\. Angle (B) measures "
        r"\\\((.+?)\\\) and angle (C|DAC) measures \\\((.+?)\\\)\.",
        story,
    )
    at_b, value = _degrees(first), _degrees(second)

    def measure(at_c: float) -> float:
        a, b, c = _built(at_b, at_c)
        # D on BC at the same distance from A as from B.
        t = walk(lambda x: math.dist(a, (x, 0.0)) - x, 0.0, c[0])
        return _angle_at(a, (t, 0.0), c)

    if other == "C":
        _match(r"What is the measure, in degrees, of angle DAC\?", question)
        return _number(measure(value))
    _match(r"What is the measure, in degrees, of angle C\?", question)
    return _number(walk(lambda c: measure(c) - value, 1.0, 180 - 2 * at_b - 0.5))


def _solve_compared(story: str, question: str) -> Fraction:
    k, more, way = _match(
        r"In triangle ABC, the measure of angle A is (\d+) times the measure of angle B, and "
        r"angle C measures (\d+)° (more|less) than angle B\.",
        story,
    )
    (name,) = _match(
        r"What is the measure, in degrees, of an exterior angle at vertex (A|C)\?", question
    )
    k, more = int(k), int(more) * (1 if way == "more" else -1)
    b = walk(lambda t: k * t + t + (t + more) - 180, 0.0, 180.0)
    measures = {"A": k * b, "B": b, "C": b + more}
    apex, left, right = _built(measures["B"], measures["C"])
    corners = {"A": apex, "B": left, "C": right}
    others = [p for n, p in corners.items() if n != name]
    vertex = corners[name]
    beyond = (2 * vertex[0] - others[0][0], 2 * vertex[1] - others[0][1])
    return _number(_angle_at(vertex, beyond, others[1]))


def solve_angles(q: Printed) -> Fraction:
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if story.startswith("Two straight lines"):
        if question != ASK_X:
            raise ValueError(f"unknown question: {question!r}")
        return _solve_crossing(story)
    if story.startswith("Lines j and k"):
        if question != ASK_X:
            raise ValueError(f"unknown question: {question!r}")
        return _solve_parallel(story)
    if "is extended past C" in story:
        if question != ASK_X:
            raise ValueError(f"unknown question: {question!r}")
        return _solve_exterior(story)
    if story.startswith("In triangle PQR, sides"):
        return _solve_isosceles(story, question)
    if "BD = BC" in story:
        return _solve_two_isosceles(story, question)
    if "AD = BD" in story:
        return _solve_cut(story, question)
    if "times the measure of angle B" in story:
        return _solve_compared(story, question)
    if story.startswith("In triangle PQR, angle"):
        one, first, two, second = _match(
            r"In triangle PQR, angle (P|Q|R) measures \\\((.+?)\\\) and angle (P|Q|R) measures "
            r"\\\((.+?)\\\)\.",
            story,
        )
        (third,) = _match(r"What is the measure, in degrees, of angle (P|Q|R)\?", question)
        if len({one, two, third}) != 3:
            raise ValueError("the question asks about a given angle")
        # Build the triangle from the two angles and measure the third.
        a, b, c = _built(_degrees(first), _degrees(second))
        return _number(_angle_at(a, b, c))
    raise ValueError(f"unknown story: {story!r}")


# -- solvers of the similar triangles -------------------------------------------


def _triangle(ab: float, bc: float, turn: float = 1.1):
    """A, B, C with AB and BC of these lengths and an arbitrary angle between them at B."""
    b = (0.0, 0.0)
    return _at(b, 0.0, ab), b, _at(b, turn, bc)


def _scaled(points, factor: float):
    return [(x * factor + 3.0, y * factor - 2.0) for x, y in points]


def _shoelace(a, b, c) -> float:
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2


def _solve_side(story: str) -> Fraction:
    ab, bc, de = map(
        int,
        _match(rf"{re.escape(LIKE)} AB = (\d+), BC = (\d+), and DE = (\d+)\.", story),
    )
    first = _triangle(ab, bc)
    scale = walk(lambda k: math.dist(*_scaled(first[:2], k)) - de, 0.001, 1000.0)
    second = _scaled(first, scale)
    return _number(math.dist(second[1], second[2]))


def _solve_angle(story: str) -> Fraction:
    first, second, k = _match(
        rf"{re.escape(LIKE)} Angle A measures \\\((.+?)\\\), angle B measures \\\((.+?)\\\), "
        r"and DE is (\d+) times AB\.",
        story,
    )
    a, b = _degrees(first), _degrees(second)
    c_a, c_b, c_c = _built(b, 180 - a - b)
    _, _, f = _scaled((c_a, c_b, c_c), float(k))
    d, e, _ = _scaled((c_a, c_b, c_c), float(k))
    return _number(_angle_at(f, d, e))


def _solve_parallel_side(story: str, question: str) -> Fraction:
    ad, db, given, length = _match(
        r"In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is parallel "
        r"to BC\. AD = (\d+), DB = (\d+), and (DE|BC) = (\d+)\.",
        story,
    )
    (asked,) = _match(r"What is the length of (DE|BC)\?", question)
    if asked == given:
        raise ValueError("the question asks what is given")
    ad, db, length = int(ad), int(db), int(length)
    a, b, c = (0.0, 0.0), (float(ad + db), 0.0), (3.0, 7.0)
    d = (float(ad), 0.0)
    e = _meet(d, math.atan2(c[1] - b[1], c[0] - b[0]), a, math.atan2(c[1], c[0]))
    ratio = math.dist(d, e) / math.dist(b, c)
    return _number(length / ratio if given == "DE" else length * ratio)


def _solve_perimeter(story: str, question: str) -> Fraction:
    one, two, three, total = map(
        int,
        _match(
            r"Triangle ABC has sides of length (\d+), (\d+), and (\d+)\. It is similar to "
            r"triangle DEF, which has a perimeter of (\d+)\.",
            story,
        ),
    )
    if 2 * max(one, two, three) >= one + two + three:
        raise ValueError("no triangle has these sides")
    (word,) = _match(
        r"What is the length of the (longest|shortest) side of triangle DEF\?", question
    )
    factor = walk(lambda k: k * (one + two + three) - total, 0.0, 1000.0)
    return _number((max if word == "longest" else min)(one, two, three) * factor)


def _solve_area(story: str, question: str) -> Fraction:
    by_area = re.fullmatch(
        rf"{re.escape(LIKE)} AB = (\d+), DE = (\d+), and the area of triangle ABC is (\d+)\.", story
    )
    turn = 1.1
    if by_area:
        _match(r"What is the area of triangle DEF\?", question)
        ab, de, area = map(int, by_area.groups())
        height = 2 * area / (ab * math.sin(turn))
        small = _triangle(ab, height, turn)
        if abs(_shoelace(*small) - area) > 1e-6:
            raise ValueError("the built triangle has another area")
        large = _scaled(small, de / ab)
        return _number(_shoelace(*large))
    ab, small_area, large_area = map(
        int,
        _match(
            rf"{re.escape(LIKE)} AB = (\d+), the area of triangle ABC is (\d+), and the area of "
            r"triangle DEF is (\d+)\.",
            story,
        ),
    )
    _match(r"What is the length of DE\?", question)
    height = 2 * small_area / (ab * math.sin(turn))
    small = _triangle(ab, height, turn)
    scale = walk(lambda k: _shoelace(*_scaled(small, k)) - large_area, 0.0001, 1000.0)
    return _number(math.dist(*_scaled(small, scale)[:2]))


def _solve_lower(story: str, question: str) -> Fraction:
    head = (
        r"In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is parallel "
        r"to BC\. "
    )
    sides = re.fullmatch(head + r"DE = (\d+), BC = (\d+), and AD = (\d+)\.", story)
    a, c = (0.0, 0.0), (3.0, 7.0)

    def cut(ab: float, ad: float) -> tuple[float, tuple[float, float], tuple[float, float]]:
        b, d = (ab, 0.0), (ad, 0.0)
        e = _meet(d, math.atan2(c[1] - b[1], c[0] - b[0]), a, math.atan2(c[1], c[0]))
        return math.dist(d, e) / math.dist(b, c), b, e

    if sides:
        _match(r"What is the length of DB\?", question)
        de, bc, ad = map(int, sides.groups())
        db = walk(lambda t: cut(ad + t, ad)[0] - de / bc, 0.0001, 1000.0)
        return _number(db)
    ad, db, ac = map(int, _match(head + r"AD = (\d+), DB = (\d+), and AC = (\d+)\.", story))
    _match(r"What is the length of EC\?", question)
    b = (float(ad + db), 0.0)
    d = (float(ad), 0.0)
    scale = walk(lambda t: math.dist(a, (t * c[0], t * c[1])) - ac, 0.0001, 1000.0)
    far = (scale * c[0], scale * c[1])
    e = _meet(d, math.atan2(far[1] - b[1], far[0] - b[0]), a, math.atan2(far[1], far[0]))
    return _number(math.dist(e, far))


def _solve_proportion(q: Printed, story: str, question: str) -> list[str]:
    ad, name, value, given, length = _match(
        r"In triangle ABC, point D lies on side AB, point E lies on side AC, and DE is parallel "
        r"to BC\. AD = N, (DB|AB) = N, and (DE|BC) = N\.",
        story,
    )
    (asked,) = _match(
        r"Which equation can be used to find \\\(x\\\), the length of (DE|BC)\?", question
    )
    if asked == given:
        raise ValueError("the question asks what is given")
    ad, value, length = int(ad), int(value), int(length)
    ab = value if name == "AB" else ad + value
    if ab <= ad:
        raise ValueError("D does not lie on side AB")
    a, b, c = (0.0, 0.0), (float(ab), 0.0), (3.0, 7.0)
    d = (float(ad), 0.0)
    e = _meet(d, math.atan2(c[1] - b[1], c[0] - b[0]), a, math.atan2(c[1], c[0]))
    ratio = math.dist(d, e) / math.dist(b, c)
    x = _number(length / ratio if given == "DE" else length * ratio)

    def holds(tex: str) -> bool:
        left, right = mathread.read_equation(tex)
        return left.exact(x=x) == right.exact()

    return exact_options(q, holds)


def solve_similar(q: Printed):
    story, question = q.stem[0]["text"], plain_text(q.stem[-1:])
    if question.startswith("Which equation"):
        return _solve_proportion(q, story, question)
    if "Angle A measures" in story:
        if question != "What is the measure, in degrees, of angle F?":
            raise ValueError(f"unknown question: {question!r}")
        return _solve_angle(story)
    if question == "What is the length of EF?":
        return _solve_side(story)
    if story.startswith("Triangle ABC has sides"):
        return _solve_perimeter(story, question)
    if "area of triangle ABC" in story:
        return _solve_area(story, question)
    if "parallel to BC" in story:
        if question in ("What is the length of DB?", "What is the length of EC?"):
            return _solve_lower(story, question)
        return _solve_parallel_side(story, question)
    raise ValueError(f"unknown story: {story!r}")


# -- checks of the hand-written questions ------------------------------------------


def _read(q, story: str | None, question: str) -> list[str]:
    """The groups of the figure's description (or first paragraph) and then of the question line.
    Both must be recognized, so that a changed question is not answered as the old one."""
    first = q.stem[0]["long_description" if q.stem[0]["type"] == "figure" else "text"]
    found = []
    for pattern, text in ((story, first), (question, plain_text(q.stem[-1:]))):
        match = re.fullmatch(pattern, text) if pattern else None
        if pattern and not match:
            raise ValueError(f"another question than the one this check answers: {text!r}")
        found += list(match.groups()) if match else []
    return found


def _same_side(q) -> Fraction:
    """s01: two level lines and a third at the labeled angle; the other angle is measured."""
    (angle,) = _read(
        q,
        r"Two horizontal lines, m above n, are crossed by a third line, t, which rises from lower "
        r"left to upper right\. Two angles between lines m and n are marked, both on the right "
        r"side of line t\. The angle at line n is labeled (\d+)°, and the angle at line m is "
        r"labeled x°\.",
        r"In the figure, lines \\\(m\\\) and \\\(n\\\) are parallel\. What is the value of "
        r"\\\(x\\\)\?",
    )
    tilt = math.radians(int(angle))
    low = (0.0, 0.0)
    high = _meet(low, tilt, (0.0, 1.0), 0.0)
    return _number(_angle_at(high, (high[0] + 1, high[1]), low))


def _base_side(q) -> str:
    """s02: the triangle is built with sides in the labeled lengths and BC is measured."""
    ad, db, de = map(
        int,
        _read(
            q,
            r"Triangle ABC has side BC along the bottom\. Point D lies on side AB and point E lies "
            r"on side AC, and a segment joins them\. The length from A to D is labeled (\d+), the "
            r"length from D to B is labeled (\d+), and segment DE is labeled (\d+)\. No other "
            r"length is marked\.",
            r"In the figure, \\\(DE\\\) is parallel to \\\(BC\\\)\. What is the length of "
            r"\\\(BC\\\)\?",
        ),
    )

    def parallel_length(bc: float) -> float:
        b, c = (0.0, 0.0), (bc, 0.0)
        a = (bc / 3, 7.0)
        d = _at(a, math.atan2(b[1] - a[1], b[0] - a[0]), math.dist(a, b) * ad / (ad + db))
        e = _meet(d, 0.0, a, math.atan2(c[1] - a[1], c[0] - a[0]))
        return math.dist(d, e)

    length = _number(walk(lambda bc: parallel_length(bc) - de, 0.001, 1000.0))
    (found,) = [
        ident
        for ident, content in q.options.items()
        if mathread.read_expr(formulas(content)[0]).exact() == length
    ]
    return found


def _apex(q) -> Fraction:
    """s04: the base angle is read off the parallel segment, and the triangle is built."""
    (angle,) = _read(
        q,
        r"Triangle ABC has side BC along the bottom and vertex A above it\. A segment runs from A "
        r"to the right, to a point D above C\. The angle at A between segment AD and side AC is "
        r"labeled (\d+)°\.",
        r"In the figure, \\\(AB = AC\\\), and \\\(AD\\\) is parallel to \\\(BC\\\)\. What is the "
        r"measure, in degrees, of angle \\\(BAC\\\)\?",
    )

    def beside(base: float) -> float:
        a, _, c = _built(base, base)
        return _angle_at(a, (a[0] + 1, a[1]), c)

    base = walk(lambda t: beside(t) - int(angle), 0.5, 89.5)
    a, b, c = _built(base, base)
    return _number(_angle_at(a, b, c))


def _crossing_point(q) -> Fraction:
    """s05: a figure with these two parallel sides and this diagonal, and where the two cross."""
    ab, cd, ac = map(
        int,
        _read(
            q,
            r"Four-sided figure ABCD has side AB along the bottom and side CD along the top, and "
            r"CD is the shorter of the two\. Segments AC and BD cross inside the figure at point "
            r"E\. Side AB is labeled (\d+) and side CD is labeled (\d+)\.",
            r"In the figure, \\\(AB\\\) is parallel to \\\(CD\\\), and \\\(AC = (\d+)\\\)\. What "
            r"is the length of \\\(AE\\\)\?",
        ),
    )
    a, b = (0.0, 0.0), (float(ab), 0.0)
    c = _at(a, 0.9, float(ac))
    d = (c[0] - cd, c[1])
    e = _meet(a, math.atan2(c[1], c[0]), b, math.atan2(d[1] - b[1], d[0] - b[0]))
    return _number(math.dist(a, e))


def _matched(q) -> Fraction:
    """s06: the sides are put on the letters of the second triangle, then the asked one is read."""
    *second, one, two, three = _read(
        q,
        r"Triangle \\\(ABC\\\) is congruent to triangle \\\(KLM\\\), with \\\(A\\\), \\\(B\\\), "
        r"and \\\(C\\\) corresponding to \\\(([KLM])\\\), \\\(([KLM])\\\), and \\\(([KLM])\\\), "
        r"in that order\. \\\(AB = (\d+)\\\), \\\(BC = (\d+)\\\), and \\\(AC = (\d+)\\\)\.",
        r"What is the value of \\\(KL \+ KM\\\)\?",
    )
    image = dict(zip("ABC", second, strict=True))
    sides = {
        frozenset((image[left], image[right])): int(value)
        for (left, right), value in zip(("AB", "BC", "AC"), (one, two, three), strict=True)
    }
    return Fraction(sides[frozenset("KL")] + sides[frozenset("KM")])


def _longest_third(q) -> Fraction:
    """s07: every whole length is tried, and kept if the three corners do not fall in a line."""
    one, two = map(
        int,
        _read(
            q,
            r"Two sides of a triangle have lengths (\d+) and (\d+)\. The length of the third side "
            r"is a whole number\.",
            r"What is the greatest possible length of the third side\?",
        ),
    )

    def closes(third: int) -> bool:
        return abs(one * one + two * two - third * third) < 2 * one * two  # a cosine inside (-1, 1)

    return Fraction(max(third for third in range(1, one + two + 2) if closes(third)))


def _enough(q) -> str:
    """s08: for each option, triangles DEC that satisfy it are built at several angles at E, and
    the option is kept only if every one of them has AEB's shape."""
    ae, be = map(
        int,
        _read(
            q,
            r"Two segments, AD and BC, cross at point E\. Segment AB joins their upper ends and "
            r"segment CD joins their lower ends, so there are two triangles that meet only at E\. "
            r"AE is labeled (\d+) and BE is labeled (\d+)\.",
            r"In the figure, segments \\\(AD\\\) and \\\(BC\\\) intersect at \\\(E\\\)\. Which "
            r"additional information is enough to prove that triangle \\\(AEB\\\) is similar to "
            r"triangle \\\(DEC\\\)\?",
        ),
    )
    grid = [0.5 * step for step in range(1, 61)]
    one = r"\\\((AB|CD|DE|CE) = (\d+)\\\)"

    def proves(content) -> bool:
        match = re.fullmatch(f"{one} and {one}", plain_text(content))
        if not match:
            raise ValueError(f"unknown option: {plain_text(content)!r}")
        given = {match[1]: int(match[2]), match[3]: int(match[4])}
        if "AB" in given:
            angles = [math.acos((ae**2 + be**2 - given["AB"] ** 2) / (2 * ae * be))]
        else:
            angles = [math.radians(d) for d in (20, 40, 60, 80, 100, 130)]
        built = []
        for angle in angles:
            for ce in [given["CE"]] if "CE" in given else grid:
                if "DE" in given:
                    lengths = [given["DE"]]
                elif "CD" in given:
                    under = given["CD"] ** 2 - (ce * math.sin(angle)) ** 2
                    middle = ce * math.cos(angle)
                    roots = (
                        [middle - math.sqrt(under), middle + math.sqrt(under)] if under >= 0 else []
                    )
                    lengths = [root for root in roots if root > 0]
                else:
                    lengths = grid
                for de in lengths:
                    if "CD" in given:
                        third = math.sqrt(de * de + ce * ce - 2 * de * ce * math.cos(angle))
                        if abs(third - given["CD"]) > 1e-6:
                            continue
                    built.append((de, ce))
        return bool(built) and all(abs(de * be - ce * ae) < 1e-6 for de, ce in built)

    (found,) = [ident for ident, content in q.options.items() if proves(content)]
    return found


CHECKS = {
    "s01": _same_side,
    "s02": _base_side,
    "s04": _apex,
    "s05": _crossing_point,
    "s06": _matched,
    "s07": _longest_third,
    "s08": _enough,
}

TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        draw_angles,
        solve_angles,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        draw_similar,
        solve_similar,
        est_seconds=SECONDS,
        author=AUTHOR,
    ),
]
