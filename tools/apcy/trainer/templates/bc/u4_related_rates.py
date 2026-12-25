r"""Unit 4 related rates, told in words with units.

``t1`` is typed: a rectangle, a cube and a point on a curve (easy); a ladder, two travellers and a
circle or sphere whose area or volume grows at a multiple of pi (medium); and a cone, a shadow, an
angle of elevation and a distance to a moving point (hard).

``t2`` chooses among answers in pi: the rate of an area or volume from the radius (easy), the rate
of a radius or depth from a volume rate (medium) and the depth in a cone (hard).

``draw`` works each rate out from the differentiated relation. The solvers read only the printed
words, rebuild the situation as positions and sizes that depend on time (the ladder's height as a
square root of what the foot leaves, a radius as the root of a volume) and differentiate those
numerically at high precision. They know each sentence by heart and refuse any other. A numeric
derivative assumes the quantity is differentiable at the moment asked, which these are.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Numeric,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)

SKILL = "bc-u4-related-rates"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (the side of the right angle that is a, the side that is b, the hypotenuse)
TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25), (12, 16, 20))
NEGATIVE = "A negative value means that it is decreasing."
PI = r"\pi"


def _drawn(families, rng: Random, level: str) -> Draft:
    """One situation, drawn until it gives a question, so that a fussy one keeps its share."""
    family = rng.choice(families)
    for _ in range(500):
        try:
            return family(rng)
        except Reject:
            continue
    raise Reject(f"{level}: {family} gives nothing")


def _terminates(value: Fraction) -> bool:
    rest = value.denominator
    for factor in (2, 5):
        while rest % factor == 0:
            rest //= factor
    return rest == 1


def _num(value) -> str:
    """A number inside a sentence or formula: 3, 1.5 or -4."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    if not _terminates(value):
        raise Reject("no decimal")
    return f"{float(value):g}"


def _paren(value) -> str:
    text = _num(value)
    return rf"\left({text}\right)" if value < 0 else text


def _per(rate, one: str, many: str) -> str:
    """ "1 foot" or "3 feet"."""
    return f"{_num(rate)} {one if rate == 1 else many}"


def _amount(value, unit: str) -> str:
    """A rate with its unit: "1 meter per minute", "3 meters per minute"."""
    if abs(Fraction(value)) == 1:
        head, _, tail = unit.partition(" per ")
        head = head.replace("feet", "foot")
        unit = f"{head.removesuffix('s')} per {tail}"
    return f"{_num(value)} {unit}"


def _typed(stem: list, key, unit: str, mistakes, explanation: list) -> Draft:
    """A typed rate. The key is exact to at most three decimals, so no tolerance is needed."""
    key = Fraction(key)
    if key.denominator not in (1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000):
        raise Reject("an awkward rate")
    near = distract.near(str(key), [(str(Fraction(value)), *rest) for value, *rest in mistakes])
    return Draft(
        stem=[paragraph(text) for text in stem],
        answer=Numeric(str(key), near, unit=unit),
        explanation=explanation,
    )


def _work(words: str, *lines: str) -> list:
    return [paragraph(words), *(math(line, display=True) for line in lines)]


FROZEN = "numbers-before-rates"
CHAIN = "rate-factor-missing"
SIGN = "rate-sign"
SHAPE = "wrong-relation"


# -- easy -------------------------------------------------------------------


def _rectangle(rng: Random) -> Draft:
    long, wide = rng.randint(6, 20), rng.randint(3, 15)
    u, v = rng.randint(2, 6), rng.randint(1, 5)
    grows = rng.random() < 0.5  # which side grows
    du, dw = (u, -v) if grows else (-v, u)
    key = wide * du + long * dw
    if not key or long == wide:
        raise Reject("no change")
    up = _per(u, "centimeter", "centimeters")
    down = _per(v, "centimeter", "centimeters")
    first = (
        f"Its length is increasing at {up} per second while its width is decreasing at {down} "
        "per second."
        if grows
        else f"Its length is decreasing at {down} per second while its width is increasing at "
        f"{up} per second."
    )
    unit = "square centimeters per second"
    mistakes = [
        (
            du * dw,
            "This multiplies the two rates. The product rule gives one term for each side "
            "that changes, with the other side kept.",
            CHAIN,
        ),
        (
            wide * abs(du) + long * abs(dw),
            "A side that shrinks has a negative rate, so its term takes area away.",
            SIGN,
        ),
        (
            long * du + wide * dw,
            "Each rate was multiplied by its own side. The product rule pairs "
            "each rate with the other side.",
            SHAPE,
        ),
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            "A rectangle is changing shape. " + first,
            f"At what rate, in {unit}, is its area changing when the length is {long} "
            f"centimeters and the width is {wide} centimeters? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                "Differentiate the area with the product rule, then put in the moment's values.",
                r"A = \ell w \qquad \frac{dA}{dt} = w\frac{d\ell}{dt} + \ell\frac{dw}{dt}",
                rf"\frac{{dA}}{{dt}} = {wide} \cdot {_paren(du)} + {long} \cdot {_paren(dw)} = "
                rf"{key}",
            ),
            paragraph(f"The area is changing at {_amount(key, unit)}."),
        ],
    )


def _cube(rng: Random) -> Draft:
    edge = rng.randint(3, 12)
    rate = rng.choice((Fraction(1, 2), 1, 2, 3, 4, 5, Fraction(1, 4), Fraction(1, 5)))
    grows = rng.random() < 0.5
    volume = rng.random() < 0.5
    signed = rate if grows else -rate
    if volume:
        key = 3 * edge**2 * signed
        unit, asked = "cubic centimeters per minute", "volume"
        relation = r"V = s^{3} \qquad \frac{dV}{dt} = 3s^{2}\frac{ds}{dt}"
        step = rf"\frac{{dV}}{{dt}} = 3 \cdot {edge}^{{2}} \cdot {_paren(signed)} = {_num(key)}"
        mistakes = [
            (
                3 * edge**2 * (1 if grows else -1),
                r"This is \(3s^{2}\) alone, an area. Multiply "
                "by the rate of the edge.",
                CHAIN,
            ),
            (
                edge**3 * signed,
                "This multiplies the volume itself by the rate. Differentiate the volume first.",
                FROZEN,
            ),
            (-key, "A shrinking edge has a negative rate and a growing one a positive rate.", SIGN),
        ]
    else:
        key = 12 * edge * signed
        unit, asked = "square centimeters per minute", "surface area"
        relation = r"S = 6s^{2} \qquad \frac{dS}{dt} = 12s\frac{ds}{dt}"
        step = rf"\frac{{dS}}{{dt}} = 12 \cdot {edge} \cdot {_paren(signed)} = {_num(key)}"
        mistakes = [
            (
                12 * edge * (1 if grows else -1),
                r"This is \(12s\) alone. Multiply by the rate of "
                "the edge.",
                CHAIN,
            ),
            (2 * edge * signed, "This is one face. A cube has six, all growing together.", SHAPE),
            (-key, "A shrinking edge has a negative rate and a growing one a positive rate.", SIGN),
        ]
    word = "increasing" if grows else "decreasing"
    text = (
        "A block of ice in the shape of a cube is melting"
        if not grows
        else ("A crystal in the shape of a cube is growing")
    )
    return _typed(
        [
            f"{text}. Each edge is {word} at {_per(rate, 'centimeter', 'centimeters')} per minute.",
            f"At what rate, in {unit}, is the {asked} changing when each edge is {edge} "
            "centimeters long? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                f"Relate the {asked} to the edge \\(s\\), differentiate in \\(t\\), then put in "
                f"\\(s\\).",
                relation,
                step,
            ),
            paragraph(f"The {asked} is changing at {_amount(key, unit)}."),
        ],
    )


def _curve(rng: Random) -> Draft:
    p = rng.choice((-4, -3, -2, -1, 1, 2, 3, 4, 5))
    b, c = rng.randint(-6, 6), rng.randint(-5, 8)
    rate = rng.choice((2, 3, 4, 5, 6, -2, -3, -4))
    slope = 2 * p + b
    height = p * p + b * p + c
    if not slope or not b or abs(slope) == 1 or height == slope:
        raise Reject("flat or a coincidence")
    curve = f"y = {mathwrite.polynomial({2: 1, 1: b, 0: c})}"
    key = slope * rate
    unit = "units per second"
    word = "increasing" if rate > 0 else "decreasing"
    mistakes = [
        (
            slope,
            rf"This is \(\frac{{dy}}{{dx}}\), a slope. The rate in {unit} also needs the "
            "rate of x as a factor.",
            CHAIN,
        ),
        (height, "This is the height of the point, not how fast it changes.", FROZEN),
        (-key, "Keep the sign of the rate of x: it says which way the point moves.", SIGN),
        (
            2 * p * rate,
            rf"The term \({mathwrite.term(b, 'x')}\) was lost: its derivative is "
            rf"\({b}\), not 0.",
            SHAPE,
        ),
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            rf"A point moves along the curve \({curve}\). As it passes the place where "
            rf"\(x = {p}\), its x-coordinate is {word} at {_amount(abs(rate), unit)}.",
            f"At what rate, in {unit}, is its y-coordinate changing at that moment? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                "Differentiate the curve with respect to time, then put in the point.",
                rf"\frac{{dy}}{{dt}} = {_paren_sum(b)}\frac{{dx}}{{dt}}",
                rf"\frac{{dy}}{{dt}} = {_paren(slope)} \cdot {_paren(rate)} = {key}",
            ),
            paragraph(f"The y-coordinate is changing at {_amount(key, unit)}."),
        ],
    )


def _paren_sum(b: int) -> str:
    return rf"\left({mathwrite.linear(2, b)}\right)"


# -- medium -----------------------------------------------------------------


def _ladder(rng: Random) -> Draft:
    a, b, length = rng.choice(TRIPLES)
    foot, top = rng.choice(((a, b), (b, a)))
    rate = rng.choice((1, 2, 3, 4, 6, Fraction(1, 2), Fraction(3, 2)))
    away = rng.random() < 0.6
    foot_rate = rate if away else -rate
    key = -Fraction(foot, top) * foot_rate
    unit = "feet per second"
    action = "pulled away from the wall" if away else "pushed toward the wall"
    mistakes = [
        (
            -key,
            "The sign is wrong: the top comes down when the foot moves out, and rises when the "
            "foot moves in.",
            SIGN,
        ),
        (
            -Fraction(top, foot) * foot_rate,
            "The two distances are upside down. Solve the "
            "differentiated equation for the rate of the height.",
            SHAPE,
        ),
        (
            -foot_rate,
            f"The top does not move at the foot's {_per(rate, 'foot', 'feet')} per "
            "second. The two rates depend on where the ladder is.",
            FROZEN,
        ),
        (
            -Fraction(foot, length) * foot_rate,
            "The length of the ladder stands where the height of the top belongs.",
            SHAPE,
        ),
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            f"A ladder {length} feet long leans against a vertical wall on level ground. Its foot "
            f"is being {action} at {_per(rate, 'foot', 'feet')} per second.",
            f"At what rate, in {unit}, is the height of the top changing when the foot is {foot} "
            "feet from the wall? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                rf"The foot distance \(x\) and the height \(y\) satisfy one equation at all "
                rf"times. Here "
                rf"\(y = {top}\). Differentiate it before putting in numbers that change.",
                rf"x^{{2}} + y^{{2}} = {length}^{{2}} \qquad x\frac{{dx}}{{dt}} + "
                rf"y\frac{{dy}}{{dt}} = 0",
                rf"{foot} \cdot {_paren(foot_rate)} + {top}\frac{{dy}}{{dt}} = 0 "
                rf"\quad \Rightarrow \quad \frac{{dy}}{{dt}} = {_num(key)}",
            ),
            paragraph(f"The height of the top is changing at {_amount(key, unit)}."),
        ],
    )


TRAVELLERS = (
    ("Two cyclists ride on straight roads that cross at a right angle.", "cyclist"),
    ("Two hikers walk on straight paths that meet at a right angle.", "hiker"),
    ("Two boats sail on courses that cross at a right angle.", "boat"),
)


def _travellers(rng: Random) -> Draft:
    a, b, apart = rng.choice(TRIPLES[:5])
    east, north = rng.choice(((a, b), (b, a)))
    u, v = rng.randint(3, 15), rng.randint(3, 15)
    opening, who = rng.choice(TRAVELLERS)
    toward = rng.random() < 0.7  # the second one approaches the crossing
    du, dv = u, -v if toward else v
    key = Fraction(east * du + north * dv, apart)
    if not key or u == v:
        raise Reject("no change")
    unit = "kilometers per hour"
    way = "toward" if toward else "away from"
    mistakes = [
        (du + dv, "The speeds do not simply combine: the two move at right angles.", SHAPE),
        (
            Fraction(east * u + north * v, apart)
            if toward
            else Fraction(east * u - north * v, apart),
            f"A traveler who gets nearer to the crossing has a negative rate in {unit}; one who "
            "leaves it has a positive rate.",
            SIGN,
        ),
        (
            east * du + north * dv,
            f"This is the right-hand side of the differentiated equation. Divide by the {apart} "
            "kilometers between them.",
            CHAIN,
        ),
        (
            mpmath.sqrt(u * u + v * v),
            "Pythagoras was applied to the speeds. Apply it to the distances, then differentiate.",
            FROZEN,
        ),
    ]
    mistakes = [
        (value, feedback, trap)
        for value, feedback, trap in mistakes
        if not isinstance(value, mpmath.mpf) or value == int(value)
    ]
    mistakes = [
        (int(value) if isinstance(value, mpmath.mpf) else value, feedback, trap)
        for value, feedback, trap in mistakes
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            f"{opening} One {who} is {east} kilometers east of the crossing and moving away from "
            f"it at {u} {unit}. The other is {north} kilometers north of the crossing and moving "
            f"{way} it at {v} {unit}.",
            f"At what rate, in {unit}, is the distance between them changing at this moment? "
            + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                rf"With \(x\) east and \(y\) north of the crossing, the distance \(z\) is {apart} "
                rf"now. "
                "Differentiate the equation before using the numbers.",
                r"z^{2} = x^{2} + y^{2} \qquad z\frac{dz}{dt} = x\frac{dx}{dt} + y\frac{dy}{dt}",
                rf"{apart}\frac{{dz}}{{dt}} = {east} \cdot {du} + {north} \cdot {_paren(dv)}",
                rf"\frac{{dz}}{{dt}} = {_num(key)}",
            ),
            paragraph(f"The distance is changing at {_amount(key, unit)}."),
        ],
    )


def _round(rng: Random) -> Draft:
    sphere = rng.random() < 0.5
    grows = rng.random() < 0.5
    radius = rng.randint(2, 6)
    rate = rng.choice((Fraction(1, 4), Fraction(1, 2), 1, 2, 3, Fraction(3, 2)))
    signed = rate if grows else -rate
    k = (4 * radius**2 if sphere else 2 * radius) * rate
    if k.denominator != 1:
        raise Reject("a fraction of pi")
    coefficient = mathwrite.term(k, PI)
    word = "increasing" if grows else "decreasing"
    if sphere:
        text = (
            "A spherical balloon is being inflated"
            if grows
            else "A spherical snowball is melting evenly"
        )
        first = rf"{text}. Its volume is {word} at \({coefficient}\) cubic centimeters per minute."
        unit, long = "centimeters per minute", "centimeters"
        relation = r"V = \frac{4}{3}\pi r^{3} \qquad \frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        step = (
            rf"{mathwrite.term(k if grows else -k, PI)} = 4\pi \cdot {radius}^{{2}}"
            rf"\frac{{dr}}{{dt}} \quad \Rightarrow \quad \frac{{dr}}{{dt}} = {_num(signed)}"
        )
        mistakes = [
            (signed * 4, r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (
                Fraction(3 * (k if grows else -k), 4 * radius**3),
                "This divides by the volume. "
                "Differentiate first: the rate of the volume goes with the surface area.",
                FROZEN,
            ),
            (-signed, "A shrinking volume means a shrinking radius.", SIGN),
            (
                k if grows else -k,
                r"This is the number in the volume's rate. For the radius, "
                r"divide by \(4\pi r^{2}\).",
                CHAIN,
            ),
        ]
    else:
        text = (
            "Oil is spreading on water in a circular patch"
            if grows
            else "A circular puddle is drying evenly"
        )
        first = rf"{text}. Its area is {word} at \({coefficient}\) square meters per minute."
        unit, long = "meters per minute", "meters"
        relation = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = (
            rf"{mathwrite.term(k if grows else -k, PI)} = 2\pi \cdot {radius}\frac{{dr}}{{dt}} "
            rf"\quad \Rightarrow \quad \frac{{dr}}{{dt}} = {_num(signed)}"
        )
        mistakes = [
            (signed * 2, r"The 2 of \(2\pi r\) is missing.", SHAPE),
            (
                Fraction(k if grows else -k, radius**2),
                "This divides by the area. Differentiate "
                "first: the rate of the area goes with the circumference.",
                FROZEN,
            ),
            (-signed, "A shrinking area means a shrinking radius.", SIGN),
            (
                k if grows else -k,
                r"This is the number in the area's rate. For the radius, divide "
                r"by \(2\pi r\).",
                CHAIN,
            ),
        ]
    rng.shuffle(mistakes)
    return _typed(
        [
            first,
            f"At what rate, in {unit}, is the radius changing when the radius is {radius} {long}? "
            + NEGATIVE,
        ],
        signed,
        unit,
        mistakes,
        [
            *_work(
                "Differentiate the formula in \\(t\\), then put in the radius at that moment.",
                relation,
                step,
            ),
            paragraph(f"The radius is changing at {_amount(signed, unit)}."),
        ],
    )


# -- hard -------------------------------------------------------------------


def _cone(rng: Random) -> Draft:
    ratio = rng.choice(
        (
            Fraction(1, 2),
            Fraction(1, 3),
            Fraction(1, 4),
            Fraction(2, 3),
            Fraction(3, 4),
            Fraction(2, 5),
            Fraction(3, 5),
        )
    )
    scale = rng.randint(2, 6)
    tall, wide = ratio.denominator * scale, ratio.numerator * scale
    deep = rng.randint(1, tall - 1)
    radius = ratio * deep
    rate = rng.choice((Fraction(1, 4), Fraction(1, 2), 1, 2, 3))
    fills = rng.random() < 0.5
    signed = rate if fills else -rate
    k = radius**2 * rate
    if k.denominator > 25 or k.numerator > 200:
        raise Reject("an awkward volume rate")
    coefficient = mathwrite.term(k, PI)
    action = "Water is pumped into" if fills else "Water drains from the bottom of"
    unit = "meters per minute"
    flow = k if fills else -k
    mistakes = [
        (
            Fraction(3 * flow, wide**2),
            "This holds the radius at the tank's own rim. The water's radius grows with its depth.",
            SHAPE,
        ),
        (
            Fraction(3 * flow, 1) / radius**2,
            "The radius was held still while the depth changed. "
            "Write it in terms of the depth before differentiating.",
            FROZEN,
        ),
        (-signed, "Water going in raises the depth and water leaving lowers it.", SIGN),
        (
            signed / 3,
            "The 3 from the power rule was lost against the one third of the cone.",
            CHAIN,
        ),
        (
            flow / (ratio**2 * deep**3 / 3),
            "This divides by the volume of water. Differentiate the volume first.",
            FROZEN,
        ),
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            f"A tank is an inverted cone {tall} meters deep with a radius of {wide} meters at the "
            rf"top. {action} the tank at \({coefficient}\) cubic meters per minute.",
            f"At what rate, in {unit}, is the depth of the water changing when the water is "
            f"{deep} meters deep? " + NEGATIVE,
        ],
        signed,
        unit,
        mistakes,
        [
            *_work(
                "The water is a cone of the same shape, so its radius is a fixed share of its "
                r"depth \(h\). Put that in before differentiating.",
                rf"r = {mathwrite.term(ratio, 'h')} \qquad V = \frac{{1}}{{3}}\pi r^{{2}}h = "
                rf"{mathwrite.term(ratio**2 / 3, PI + ' h^{3}')}",
                rf"{mathwrite.term(flow, PI)} = {mathwrite.term(ratio**2, PI)} \cdot {deep}^{{2}}"
                rf"\frac{{dh}}{{dt}} \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {_num(signed)}",
            ),
            paragraph(f"The depth is changing at {_amount(signed, unit)}."),
        ],
    )


def _shadow(rng: Random) -> Draft:
    person, lamp = rng.choice(((6, 15), (5, 15), (6, 18), (5, 20), (6, 24), (4, 12), (5, 25)))
    speed = rng.choice((2, 3, 4, 5, 6, Fraction(9, 2)))
    away = rng.random() < 0.5
    tip = rng.random() < 0.5
    signed = speed if away else -speed
    length = Fraction(person, lamp - person) * signed
    moves = Fraction(lamp, lamp - person) * signed
    key = moves if tip else length
    unit = "feet per second"
    distance = rng.randint(8, 30)
    way = "away from" if away else "toward"
    asked = (
        "is the tip of the shadow moving, measured from the post,"
        if tip
        else "is the length of the shadow changing"
    )
    mistakes = [
        (
            length if tip else moves,
            "This is the rate of the shadow's length. The tip also moves with the person."
            if tip
            else "This is how fast the tip moves from the post. The length is measured from the "
            "person's "
            "feet.",
            SHAPE,
        ),
        (
            Fraction(person, lamp) * signed,
            "The triangles were set up with the person's distance "
            "as the whole base. The lamp's base runs to the tip of the shadow.",
            SHAPE,
        ),
        (-key, "Walking away lengthens the shadow and walking closer shortens it.", SIGN),
        (
            signed,
            f"This is the walking speed, {_num(speed)} {unit}. The shadow changes at its own rate.",
            FROZEN,
        ),
    ]
    rng.shuffle(mistakes)
    base = "z" if tip else "s"
    if tip:
        relation = (
            rf"\frac{{z}}{{{lamp}}} = \frac{{z - x}}{{{person}}} \quad \Rightarrow \quad "
            rf"z = {mathwrite.term(Fraction(lamp, lamp - person), 'x')}"
        )
        start = r"With \(x\) the person's distance and \(z\) the tip's distance from the post"
    else:
        relation = (
            rf"\frac{{x + s}}{{{lamp}}} = \frac{{s}}{{{person}}} \quad \Rightarrow \quad "
            rf"s = {mathwrite.term(Fraction(person, lamp - person), 'x')}"
        )
        start = r"With \(x\) the person's distance from the post and \(s\) the shadow's length"
    negative = " A negative value means that it is " + (
        "moving toward the post." if tip else "decreasing."
    )
    return _typed(
        [
            f"A lamp stands on a post {lamp} feet high. A person {person} feet tall walks {way} "
            f"the post on level ground at {_num(speed)} {unit}.",
            f"At what rate, in {unit}, {asked} when the person is {distance} feet from the post?"
            + negative,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                f"{start}, similar triangles give a fixed multiple. The distance {distance} does "
                "not matter.",
                relation,
                rf"\frac{{d{base}}}{{dt}} = "
                rf"{mathwrite.number(Fraction(lamp if tip else person, lamp - person))}"
                rf" \cdot {_paren(signed)} = {_num(key)}",
            ),
            paragraph(
                f"The tip moves at {_amount(key, unit)}, positive away from the post."
                if tip
                else f"The length of the shadow is changing at {_amount(key, unit)}."
            ),
        ],
    )


def _angle(rng: Random) -> Draft:
    a, b, hyp = rng.choice(TRIPLES[:2])
    ten = rng.choice((10, 20, 50, 100))
    across, high = rng.choice(((a * ten, b * ten), (b * ten, a * ten)))
    far = hyp * ten
    speed = rng.choice((2, 5, 10, 20, 25, 50))
    rising = rng.random() < 0.6
    signed = speed if rising else -speed
    key = Fraction(across * signed, far**2)
    unit = "radians per second"
    thing, motion = (
        ("balloon", "rising straight up")
        if rising
        else ("elevator", "moving straight down a tower")
    )
    mistakes = [
        (
            Fraction(signed, across),
            r"The \(\sec^{2}\theta\) from differentiating the tangent was "
            "left out.",
            CHAIN,
        ),
        (
            Fraction(signed * far**2, across**3),
            r"\(\sec^{2}\theta\) was multiplied in instead "
            "of divided out.",
            SHAPE,
        ),
        (
            Fraction(signed, far),
            r"This uses \(\cos\theta\) once. The formula needs "
            r"\(\cos^{2}\theta\).",
            SHAPE,
        ),
        (-key, "The angle grows when the object rises and shrinks when it comes down.", SIGN),
        (
            Fraction(high * signed, far**2),
            "The height stands where the distance along the ground belongs.",
            SHAPE,
        ),
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            f"An observer stands on level ground {across} meters from the point directly below a "
            f"{thing} that is {motion} at {speed} meters per second.",
            f"At what rate, in {unit}, is the angle of elevation changing when the {thing} is "
            f"{high} meters above the ground? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                rf"Relate the angle to the height \(y\), differentiate, and use "
                rf"\(\sec^{{2}}\theta = "
                rf"1 + \tan^{{2}}\theta\) with \(\tan\theta = \frac{{{high}}}{{{across}}}\).",
                rf"\tan\theta = \frac{{y}}{{{across}}} \qquad "
                rf"\sec^{{2}}\theta\frac{{d\theta}}{{dt}} = "
                rf"\frac{{1}}{{{across}}}\frac{{dy}}{{dt}}",
                rf"\frac{{d\theta}}{{dt}} = \frac{{{across} \cdot {_paren(signed)}}}"
                rf"{{{across}^{{2}} + {high}^{{2}}}} = {_num(key)}",
            ),
            paragraph(f"The angle is changing at {_amount(key, unit)}."),
        ],
    )


def _distance(rng: Random) -> Draft:
    a, b, hyp = rng.choice(TRIPLES[:4])
    x, y = rng.choice(((a, b), (b, a)))
    slope = rng.choice((2, 4, 6, 8))  # the number in front of x under the root
    constant = y * y - slope * x
    half = Fraction(slope, 2)
    if not constant:
        raise Reject("through the origin")
    if constant == half * half:
        raise Reject("the distance is x plus a number, so the answer is the rate given")
    rate = rng.choice((1, 2, 3, 4, 5, hyp, -hyp, -2))
    key = Fraction((x + half) * rate, hyp)
    if not key:
        raise Reject("no change")
    under = mathwrite.linear(slope, constant)
    unit = "units per second"
    word = "increasing" if rate > 0 else "decreasing"
    mistakes = [
        (
            Fraction(x * rate, hyp),
            "Only the x part was differentiated. y also changes as the point moves.",
            CHAIN,
        ),
        (
            (x + half) * rate,
            f"This is the rate of half the squared distance. Divide by the distance, {hyp} units.",
            CHAIN,
        ),
        (
            rate * mpmath.sqrt(1 + (half / y) ** 2),
            "Pythagoras was applied to the two rates. That "
            "gives the speed along the curve, not the rate of the distance.",
            FROZEN,
        ),
        (-key, "Keep the sign of the rate of x all the way through.", SIGN),
        (
            Fraction((x + slope) * rate, hyp),
            r"The derivative of the square root has a 2 below: "
            r"\(\frac{d}{du}\sqrt{u} = \frac{1}{2\sqrt{u}}\).",
            SHAPE,
        ),
    ]
    mistakes = [
        (value, feedback, trap)
        for value, feedback, trap in mistakes
        if not isinstance(value, mpmath.mpf)
    ]
    rng.shuffle(mistakes)
    return _typed(
        [
            rf"A point moves along the curve \(y = \sqrt{{{under}}}\). As it passes "
            rf"\(({x}, {y})\), its x-coordinate is {word} at {_amount(abs(rate), unit)}.",
            f"At what rate, in {unit}, is its distance from the origin changing at that moment? "
            + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *_work(
                rf"On the curve the square of the distance \(D\) is a function of \(x\) alone, and "
                rf"\(D = {hyp}\) at this point.",
                rf"D^{{2}} = x^{{2}} + y^{{2}} = x^{{2}} + {_bracketed(under)}",
                rf"2D\frac{{dD}}{{dt}} = \left(2x + {slope}\right)"
                r"\frac{dx}{dt}",
                rf"2 \cdot {hyp}\frac{{dD}}{{dt}} = {_paren(2 * x + slope)} \cdot {_paren(rate)}",
                rf"\frac{{dD}}{{dt}} = {_num(key)}",
            ),
            paragraph(f"The distance is changing at {_amount(key, unit)}."),
        ],
    )


def _bracketed(tex: str) -> str:
    return rf"\left({tex}\right)"


_EASY = (_rectangle, _cube, _curve)
_MEDIUM = (_ladder, _travellers, _round)
_HARD = (_cone, _shadow, _angle, _distance)


def _draw_typed(rng: Random, level: str) -> Draft:
    return _drawn({"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level], rng, level)


# -- t2: answers in pi ------------------------------------------------------


def _pi(coefficient, power: int) -> str:
    """``coefficient`` times pi, or over pi."""
    value = Fraction(coefficient)
    if power > 0:
        return mathwrite.term(value, PI)
    sign = "-" if value < 0 else ""
    top, bottom = abs(value.numerator), value.denominator
    below = PI if bottom == 1 else rf"{bottom}{PI}"
    return rf"{sign}\frac{{{top}}}{{{below}}}"


def _choose(rng: Random, stem: list, key: str, mistakes, why: str, explanation: list) -> Draft:
    answer = distract.choices(
        key,
        [(tex, feedback, trap) for tex, feedback, trap in mistakes],
        why=why,
        show=math,
        rng=rng,
    )
    return Draft(
        stem=[paragraph(t) for t in stem],
        answer=answer,
        explanation=explanation,
        identity=" ".join(stem),
    )


def _forward(rng: Random) -> Draft:
    """The rate of an area or volume from the rate of the radius."""
    shape = rng.choice(("circle", "sphere", "surface"))
    radius = rng.randint(3, 9)
    rate = rng.choice((2, 3, 4, 5, 6))
    r, v = radius, rate
    if shape == "circle":
        intro = (
            f"A stone lands in a pond, and the radius of the circular ripple grows at {v} "
            "centimeters per second."
        )
        quantity, unit = "area inside the ripple", "square centimeters per second"
        key = _pi(2 * r * v, 1)
        formula = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = rf"\frac{{dA}}{{dt}} = 2\pi \cdot {r} \cdot {v} = {key}"
        mistakes = [
            (
                _pi(2 * r, 1),
                f"The rate of the radius, {v} centimeters per second, is missing.",
                CHAIN,
            ),
            (
                _pi(r * r * v, 1),
                "The area was multiplied by the rate. Differentiate the area first.",
                FROZEN,
            ),
            (_pi(r * r, 1), "This is the area at that moment, not how fast it changes.", FROZEN),
            (
                _pi(v * v, 1),
                "The rate was put where the radius goes, without differentiating.",
                FROZEN,
            ),
            (_pi(r * v, 1), r"The 2 of \(2\pi r\) is missing.", SHAPE),
        ]
    elif shape == "sphere":
        intro = f"The radius of a spherical soap bubble grows at {v} millimeters per second."
        quantity, unit = "volume", "cubic millimeters per second"
        key = _pi(4 * r * r * v, 1)
        formula = r"V = \frac{4}{3}\pi r^{3} \qquad \frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        step = rf"\frac{{dV}}{{dt}} = 4\pi \cdot {r}^{{2}} \cdot {v} = {key}"
        mistakes = [
            (
                _pi(4 * r * r, 1),
                f"The rate of the radius, {v} millimeters per second, is missing.",
                CHAIN,
            ),
            (
                _pi(Fraction(4 * r**3 * v, 3), 1),
                "The volume was multiplied by the rate. Differentiate the volume first.",
                FROZEN,
            ),
            (_pi(Fraction(4 * r**3, 3), 1), "This is the volume, not its rate.", FROZEN),
            (
                _pi(4 * r * r * v * 3, 1),
                r"The 3 from the power does not stay: it cancels the 3 "
                "below.",
                SHAPE,
            ),
            (
                _pi(2 * r * v, 1),
                "This is the rate for a circle's area, not a sphere's volume.",
                SHAPE,
            ),
        ]
    else:
        intro = f"The radius of a spherical balloon grows at {v} centimeters per second."
        quantity, unit = "surface area", "square centimeters per second"
        key = _pi(8 * r * v, 1)
        formula = r"S = 4\pi r^{2} \qquad \frac{dS}{dt} = 8\pi r\frac{dr}{dt}"
        step = rf"\frac{{dS}}{{dt}} = 8\pi \cdot {r} \cdot {v} = {key}"
        mistakes = [
            (
                _pi(8 * r, 1),
                f"The rate of the radius, {v} centimeters per second, is missing.",
                CHAIN,
            ),
            (
                _pi(4 * r * r * v, 1),
                "This is the rate of the volume. The question asks for the surface.",
                SHAPE,
            ),
            (_pi(4 * r * r, 1), "This is the surface area, not its rate.", FROZEN),
            (_pi(4 * r * v, 1), r"The power rule doubles \(4\pi r\): it gives \(8\pi r\).", SHAPE),
            (_pi(2 * r * v, 1), "This is the rate for a flat circle, not the whole sphere.", SHAPE),
        ]
    return _choose(
        rng,
        [
            intro,
            f"At what rate, in {unit}, is the {quantity} increasing when the radius is {r} "
            f"{'millimeters' if shape == 'sphere' else 'centimeters'}?",
        ],
        key,
        mistakes,
        f"Differentiating brings in the rate of the radius. The result is in {unit}.",
        [
            *_work(r"Differentiate in \(t\), then put in the moment's radius.", formula, step),
            paragraph(rf"So the {quantity} grows at \({key}\) {unit}."),
        ],
    )


def _reverse(rng: Random) -> Draft:
    """The rate of a radius or a depth from a volume rate that has no pi."""
    shape = rng.choice(("sphere", "cylinder", "area"))
    r = rng.randint(2, 9)
    q = rng.choice((5, 10, 12, 18, 20, 24, 30, 36, 45, 48, 60, 72, 90, 100))
    reason = "The volume rate is the sphere's surface area times the radius rate."
    if shape == "sphere":
        intro = f"Air is pumped into a spherical balloon at {q} cubic centimeters per second."
        asked = f"radius increasing when the radius is {r} centimeters"
        unit = "centimeters per second"
        key = _pi(Fraction(q, 4 * r * r), -1)
        formula = r"V = \frac{4}{3}\pi r^{3} \qquad \frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        step = (
            rf"{q} = 4\pi \cdot {r}^{{2}}\frac{{dr}}{{dt}} \quad \Rightarrow \quad "
            rf"\frac{{dr}}{{dt}} = {key}"
        )
        mistakes = [
            (
                _pi(4 * r * r * q, 1),
                "The volume rate was multiplied by the surface area. It divides.",
                SHAPE,
            ),
            (
                _pi(Fraction(3 * q, 4 * r**3), -1),
                "This divides by the volume. Differentiate first.",
                FROZEN,
            ),
            (_pi(Fraction(q, r * r), -1), r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (_pi(Fraction(q, 2 * r), -1), "This uses the rate of a circle's area.", SHAPE),
            (_pi(Fraction(q, 4 * r), -1), r"The radius is squared in \(4\pi r^{2}\).", SHAPE),
        ]
    elif shape == "cylinder":
        reason = "The volume rate is the area of the base times the depth rate."
        tall = rng.randint(r + 1, 20)
        intro = (
            f"Grain pours into an upright cylindrical bin of radius {r} feet at {q} cubic feet "
            f"per minute. The bin is {tall} feet tall."
        )
        asked = "depth of the grain increasing"
        unit = "feet per minute"
        key = _pi(Fraction(q, r * r), -1)
        formula = (
            rf"V = \pi \cdot {r}^{{2}}h \qquad \frac{{dV}}{{dt}} = {r * r}\pi\frac{{dh}}{{dt}}"
        )
        step = (
            rf"{q} = {r * r}\pi\frac{{dh}}{{dt}} \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {key}"
        )
        mistakes = [
            (
                _pi(r * r * q, 1),
                "The volume rate was multiplied by the base area. It divides.",
                SHAPE,
            ),
            (
                _pi(Fraction(q, 2 * r), -1),
                "This divides by the circumference, not the area of the base.",
                SHAPE,
            ),
            (
                _pi(Fraction(q, r), -1),
                "The radius must be squared for the area of the base.",
                SHAPE,
            ),
            (
                _pi(Fraction(q, r * r * tall), -1),
                "This divides by the volume of the whole bin. Only the base area links the rates.",
                FROZEN,
            ),
            (_pi(Fraction(3 * q, r * r), -1), "A cylinder has no factor of one third.", SHAPE),
        ]
    else:
        reason = "The area rate is the circumference times the radius rate."
        intro = f"The area of a circular ink blot grows at {q} square millimeters per second."
        asked = f"radius increasing when the radius is {r} millimeters"
        unit = "millimeters per second"
        key = _pi(Fraction(q, 2 * r), -1)
        formula = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = (
            rf"{q} = 2\pi \cdot {r}\frac{{dr}}{{dt}} \quad \Rightarrow \quad \frac{{dr}}{{dt}} = "
            rf"{key}"
        )
        mistakes = [
            (
                _pi(2 * r * q, 1),
                "The area rate was multiplied by the circumference. It divides.",
                SHAPE,
            ),
            (_pi(Fraction(q, r * r), -1), "This divides by the area. Differentiate first.", FROZEN),
            (_pi(Fraction(q, r), -1), r"The 2 of \(2\pi r\) is missing.", SHAPE),
            (_pi(Fraction(q, 2), -1), "The radius at that moment was left out.", SHAPE),
            (
                _pi(Fraction(q, 2 * r), 1),
                r"\(\pi\) belongs below: it divides with the \(2r\).",
                SHAPE,
            ),
        ]
    words = f"At what rate, in {unit}, is the {asked}?"
    return _choose(
        rng,
        [intro, words],
        key,
        mistakes,
        f"{reason} The result is in {unit}.",
        [
            *_work(
                "Differentiate the formula in \\(t\\), put in the moment, and solve for the rate.",
                formula,
                step,
            ),
            paragraph(rf"So the rate is \({key}\) {unit}."),
        ],
    )


def _cone_pi(rng: Random) -> Draft:
    ratio = rng.choice(
        (
            Fraction(1, 2),
            Fraction(1, 3),
            Fraction(2, 3),
            Fraction(3, 4),
            Fraction(2, 5),
            Fraction(3, 5),
        )
    )
    scale = rng.randint(2, 6)
    tall, wide = ratio.denominator * scale, ratio.numerator * scale
    deep = rng.randint(2, tall - 1)
    radius = ratio * deep
    q = rng.choice((2, 3, 4, 5, 6, 8, 9, 10, 12, 16, 18, 20))
    key_value = q / radius**2
    if key_value.denominator > 40 or key_value.numerator > 200:
        raise Reject("awkward")
    thing, action = rng.choice(
        (
            ("A paper cup in the shape of an inverted cone", "Juice is poured in"),
            ("A funnel tank in the shape of an inverted cone", "Oil is run in"),
            ("A reservoir in the shape of an inverted cone", "Rain water flows in"),
        )
    )
    length, unit, small = ("centimeters", "centimeters per second", "cubic centimeters per second")
    if thing.startswith("A reservoir"):
        length, unit, small = "meters", "meters per hour", "cubic meters per hour"
    key = _pi(key_value, -1)
    mistakes = [
        (
            _pi(3 * q / radius**2, -1),
            "The radius was held still. Write it in terms of the depth before differentiating.",
            FROZEN,
        ),
        (
            _pi(Fraction(3 * q, wide**2), -1),
            "This uses the rim's radius. The water's radius grows with its depth.",
            SHAPE,
        ),
        (
            _pi(Fraction(q, wide**2), -1),
            "The water's surface is smaller than the rim. Use the radius at the present depth.",
            SHAPE,
        ),
        (
            _pi(Fraction(q) / (ratio * deep**2), -1),
            "The share of the depth that gives the radius must be squared.",
            SHAPE,
        ),
        (
            _pi(3 * q / (radius**2 * deep), -1),
            "This divides by the volume of water. Differentiate the volume first.",
            FROZEN,
        ),
        (
            _pi(radius**2 * q, 1),
            "The volume rate was multiplied by the surface area. It divides.",
            SHAPE,
        ),
    ]
    stem = [
        f"{thing} is {tall} {length} deep and has a radius of {wide} {length} at the top. "
        f"{action} at {q} {small}.",
        f"At what rate, in {unit}, is the depth rising when the depth is {deep} {length}?",
    ]
    return _choose(
        rng,
        stem,
        key,
        mistakes,
        f"The volume rate is the area of the water's surface times the depth rate, in {unit}.",
        [
            *_work(
                "Similar triangles tie the radius of the water to its depth h. Then "
                "differentiate the volume.",
                rf"r = {mathwrite.term(ratio, 'h')} \qquad V = "
                rf"{mathwrite.term(ratio**2 / 3, PI + ' h^{3}')}",
                rf"{q} = {mathwrite.term(ratio**2, PI)} \cdot {deep}^{{2}}\frac{{dh}}{{dt}}"
                rf" \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {key}",
            ),
            paragraph(rf"So the depth rises at \({key}\) {unit}."),
        ],
    )


def _draw_pi(rng: Random, level: str) -> Draft:
    family = {"easy": _forward, "medium": _reverse, "hard": _cone_pi}[level]
    return _drawn((family,), rng, level)


# -- solvers: from the words, by differentiating positions and sizes --------

_N = r"(-?\d+(?:\.\d+)?)"
_NEG = re.escape(NEGATIVE)


def _value(text: str) -> mpmath.mpf:
    return mpmath.mpf(text)


def _rate_of(function) -> mpmath.mpf:
    return mathread.derivative(function, 0)


def _match(pattern: str, text: str):
    found = re.fullmatch(pattern, text)
    if found is None:
        raise ValueError(f"a sentence this does not know: {text!r}")
    return found


def _pi_multiple(tex: str) -> mpmath.mpf:
    return mathread.read_expr(tex)()


def _solve_words(q: Printed) -> mpmath.mpf:
    """The typed rate, from the two sentences."""
    first, asked = (plain_text([block]) for block in q.stem)
    with mpmath.workdps(mathread.DPS):
        return _situation(first, asked)


def _situation(first: str, asked: str) -> mpmath.mpf:
    if first.startswith("A rectangle"):
        found = _match(
            r"A rectangle is changing shape\. Its length is (increasing|decreasing) at (\d+) "
            r"centimeters? per second while its width is (increasing|decreasing) at (\d+) "
            r"centimeters? per second\.",
            first,
        )
        sizes = _match(
            r"At what rate, in square centimeters per second, is its area changing when the "
            rf"length is (\d+) centimeters and the width is (\d+) centimeters\? {_NEG}",
            asked,
        )
        du = _value(found[2]) * (1 if found[1] == "increasing" else -1)
        dw = _value(found[4]) * (1 if found[3] == "increasing" else -1)
        long, wide = _value(sizes[1]), _value(sizes[2])
        return _rate_of(lambda t: (long + du * t) * (wide + dw * t))
    if "in the shape of a cube" in first:
        found = _match(
            r"A (?:block of ice|crystal) in the shape of a cube is (?:melting|growing)\. Each "
            rf"edge is (increasing|decreasing) at {_N} centimeters? per minute\.",
            first,
        )
        wanted = _match(
            r"At what rate, in (?:cubic|square) centimeters per minute, is the (volume|surface "
            rf"area) changing when each edge is (\d+) centimeters long\? {_NEG}",
            asked,
        )
        rate = _value(found[2]) * (1 if found[1] == "increasing" else -1)
        edge = _value(wanted[2])
        if wanted[1] == "volume":
            return _rate_of(lambda t: (edge + rate * t) ** 3)
        return _rate_of(lambda t: 6 * (edge + rate * t) ** 2)
    if first.startswith("A point moves"):
        if "distance from the origin" in asked:
            found = _match(
                r"A point moves along the curve \\\(y = \\sqrt\{(.*)\}\\\)\. As it passes "
                r"\\\(\((-?\d+), (-?\d+)\)\\\), its x-coordinate is (increasing|decreasing) at "
                r"(\d+) units? per second\.",
                first,
            )
            under = mathread.read_expr(found[1])
            x0, y0 = _value(found[2]), _value(found[3])
            rate = _value(found[5]) * (1 if found[4] == "increasing" else -1)
            if not mathread.close(mpmath.sqrt(under(x=x0)), y0):
                raise ValueError("the point is not on the curve")
            _match(
                r"At what rate, in units per second, is its distance from the origin changing "
                rf"at that moment\? {_NEG}",
                asked,
            )
            return _rate_of(lambda t: mpmath.sqrt((x0 + rate * t) ** 2 + under(x=x0 + rate * t)))
        found = _match(
            r"A point moves along the curve \\\(y = (.*)\\\)\. As it passes the place where "
            r"\\\(x = (-?\d+)\\\), its x-coordinate is (increasing|decreasing) at (\d+) units? "
            r"per second\.",
            first,
        )
        _match(
            rf"At what rate, in units per second, is its y-coordinate changing at that moment\? "
            rf"{_NEG}",
            asked,
        )
        curve = mathread.read_expr(found[1])
        x0 = _value(found[2])
        rate = _value(found[4]) * (1 if found[3] == "increasing" else -1)
        return _rate_of(lambda t: curve(x=x0 + rate * t))
    if first.startswith("A ladder"):
        found = _match(
            r"A ladder (\d+) feet long leans against a vertical wall on level ground\. Its foot "
            rf"is being (pulled away from|pushed toward) the wall at {_N} (?:foot|feet) per "
            rf"second\.",
            first,
        )
        foot = _match(
            r"At what rate, in feet per second, is the height of the top changing when the foot "
            rf"is (\d+) feet from the wall\? {_NEG}",
            asked,
        )
        length, x0 = _value(found[1]), _value(foot[1])
        rate = _value(found[3]) * (1 if found[2].startswith("pulled") else -1)
        return _rate_of(lambda t: mpmath.sqrt(length**2 - (x0 + rate * t) ** 2))
    if first.startswith("Two "):
        found = _match(
            r"Two (?:cyclists ride on straight roads that cross|hikers walk on straight paths "
            r"that meet|boats sail on courses that cross) at a right angle\. One \w+ is (\d+) "
            r"kilometers east of the crossing and moving away from it at (\d+) kilometers per "
            r"hour\. The other is (\d+) kilometers north of the crossing and moving (toward|away "
            r"from) it at (\d+) kilometers per hour\.",
            first,
        )
        _match(
            r"At what rate, in kilometers per hour, is the distance between them changing at "
            rf"this moment\? {_NEG}",
            asked,
        )
        east, u, north, v = (_value(found[i]) for i in (1, 2, 3, 5))
        dv = -v if found[4] == "toward" else v
        return _rate_of(lambda t: mpmath.sqrt((east + u * t) ** 2 + (north + dv * t) ** 2))
    if first.startswith(("A spherical", "Oil is", "A circular")):
        found = _match(
            r"(?:A spherical balloon is being inflated|A spherical snowball is melting evenly|"
            r"Oil is spreading on water in a circular patch|A circular puddle is drying evenly)\. "
            r"Its (volume|area) is (increasing|decreasing) at \\\((.*)\\\) (?:cubic centimeters|"
            r"square meters) per minute\.",
            first,
        )
        wanted = _match(
            r"At what rate, in (?:centimeters|meters) per minute, is the radius changing when "
            rf"the radius is (\d+) (?:centimeters|meters)\? {_NEG}",
            asked,
        )
        rate = _pi_multiple(found[3]) * (1 if found[2] == "increasing" else -1)
        r0 = _value(wanted[1])
        if found[1] == "volume":
            start = 4 * mpmath.pi * r0**3 / 3
            return _rate_of(lambda t: mpmath.cbrt(3 * (start + rate * t) / (4 * mpmath.pi)))
        start = mpmath.pi * r0**2
        return _rate_of(lambda t: mpmath.sqrt((start + rate * t) / mpmath.pi))
    if first.startswith("A tank"):
        found = _match(
            r"A tank is an inverted cone (\d+) meters deep with a radius of (\d+) meters at the "
            r"top\. (Water is pumped into|Water drains from the bottom of) the tank at "
            r"\\\((.*)\\\) cubic meters per minute\.",
            first,
        )
        wanted = _match(
            r"At what rate, in meters per minute, is the depth of the water changing when the "
            rf"water is (\d+) meters deep\? {_NEG}",
            asked,
        )
        tall, wide, deep = _value(found[1]), _value(found[2]), _value(wanted[1])
        rate = _pi_multiple(found[4]) * (1 if found[3].startswith("Water is pumped") else -1)

        def volume(h):
            return mpmath.pi * (wide * h / tall) ** 2 * h / 3

        start = volume(deep)
        return _rate_of(
            lambda t: mpmath.cbrt((start + rate * t) * 3 * tall**2 / (mpmath.pi * wide**2))
        )
    if first.startswith("A lamp"):
        found = _match(
            r"A lamp stands on a post (\d+) feet high\. A person (\d+) feet tall walks (away "
            rf"from|toward) the post on level ground at {_N} feet per second\.",
            first,
        )
        wanted = _match(
            r"At what rate, in feet per second, (is the tip of the shadow moving, measured from "
            r"the post,|is the length of the shadow changing) when the person is (\d+) feet from "
            r"the post\? A negative value means that it is (?:moving toward the post|decreasing)\.",
            asked,
        )
        lamp, person, x0 = _value(found[1]), _value(found[2]), _value(wanted[2])
        rate = _value(found[4]) * (1 if found[3] == "away from" else -1)

        def tip(t):
            x = x0 + rate * t
            # The ray from the lamp over the head meets the ground here.
            return x * lamp / (lamp - person)

        if "tip" in wanted[1]:
            return _rate_of(tip)
        return _rate_of(lambda t: tip(t) - (x0 + rate * t))
    if first.startswith("An observer"):
        found = _match(
            r"An observer stands on level ground (\d+) meters from the point directly below a "
            r"(balloon|elevator) that is (rising straight up|moving straight down a tower) at "
            r"(\d+) "
            r"meters per second\.",
            first,
        )
        wanted = _match(
            r"At what rate, in radians per second, is the angle of elevation changing when the "
            rf"(?:balloon|elevator) is (\d+) meters above the ground\? {_NEG}",
            asked,
        )
        across, high = _value(found[1]), _value(wanted[1])
        rate = _value(found[4]) * (1 if found[3].startswith("rising") else -1)
        return _rate_of(lambda t: mpmath.atan((high + rate * t) / across))
    raise ValueError(f"a situation this does not know: {first!r}")


def _solve_pi(q: Printed) -> list[str]:
    first, asked = (plain_text([block]) for block in q.stem)
    with mpmath.workdps(mathread.DPS):
        rate = _pi_situation(first, asked)
    right = []
    for identifier, content in q.options:
        (block,) = content
        if mathread.close(mathread.read_expr(block["tex"])(), rate):
            right.append(identifier)
    return right


def _pi_situation(first: str, asked: str) -> mpmath.mpf:
    if "ripple" in first or "soap bubble" in first or re.search(r"balloon grows", first):
        found = _match(
            r"(?:A stone lands in a pond, and the radius of the circular ripple|The radius of a "
            r"spherical soap bubble|The radius of a spherical balloon) grows at (\d+) "
            r"(?:centimeters|millimeters) per second\.",
            first,
        )
        wanted = _match(
            r"At what rate, in (?:square|cubic) (?:centimeters|millimeters) per second, is the "
            r"(area inside the ripple|volume|surface area) increasing when the radius is (\d+) "
            r"(?:centimeters|millimeters)\?",
            asked,
        )
        rate, r0 = _value(found[1]), _value(wanted[2])
        size = {
            "area inside the ripple": lambda r: mpmath.pi * r**2,
            "volume": lambda r: 4 * mpmath.pi * r**3 / 3,
            "surface area": lambda r: 4 * mpmath.pi * r**2,
        }[wanted[1]]
        return _rate_of(lambda t: size(r0 + rate * t))
    if first.startswith("Air is pumped"):
        found = _match(
            r"Air is pumped into a spherical balloon at (\d+) cubic centimeters per second\.", first
        )
        wanted = _match(
            r"At what rate, in centimeters per second, is the radius increasing when the radius "
            r"is (\d+) centimeters\?",
            asked,
        )
        q, r0 = _value(found[1]), _value(wanted[1])
        start = 4 * mpmath.pi * r0**3 / 3
        return _rate_of(lambda t: mpmath.cbrt(3 * (start + q * t) / (4 * mpmath.pi)))
    if first.startswith("Grain pours"):
        found = _match(
            r"Grain pours into an upright cylindrical bin of radius (\d+) feet at (\d+) cubic "
            r"feet per minute\. The bin is \d+ feet tall\.",
            first,
        )
        _match(r"At what rate, in feet per minute, is the depth of the grain increasing\?", asked)
        radius, q = _value(found[1]), _value(found[2])
        return _rate_of(lambda t: q * t / (mpmath.pi * radius**2))
    if first.startswith("The area of a circular ink blot"):
        found = _match(
            r"The area of a circular ink blot grows at (\d+) square millimeters per second\.", first
        )
        wanted = _match(
            r"At what rate, in millimeters per second, is the radius increasing when the radius "
            r"is (\d+) millimeters\?",
            asked,
        )
        q, r0 = _value(found[1]), _value(wanted[1])
        start = mpmath.pi * r0**2
        return _rate_of(lambda t: mpmath.sqrt((start + q * t) / mpmath.pi))
    found = _match(
        r"(?:A paper cup|A funnel tank|A reservoir) in the shape of an inverted cone is (\d+) "
        r"(?:centimeters|meters) deep and has a radius of (\d+) (?:centimeters|meters) at the "
        r"top\. (?:Juice is poured in|Oil is run in|Rain water flows in) at (\d+) cubic "
        r"(?:centimeters per second|meters per hour)\.",
        first,
    )
    wanted = _match(
        r"At what rate, in (?:centimeters per second|meters per hour), is the depth rising when "
        r"the depth is (\d+) (?:centimeters|meters)\?",
        asked,
    )
    tall, wide, q, deep = (_value(v) for v in (found[1], found[2], found[3], wanted[1]))
    start = mpmath.pi * (wide * deep / tall) ** 2 * deep / 3
    return _rate_of(lambda t: mpmath.cbrt((start + q * t) * 3 * tall**2 / (mpmath.pi * wide**2)))


TEMPLATES = [
    Template(
        key,
        1,
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds={"easy": 50, "medium": 90, "hard": 120},
        author=AUTHOR,
    )
    for key, draw, solve in (("t1", _draw_typed, _solve_words), ("t2", _draw_pi, _solve_pi))
]


# -- machine checks of the hand-written questions ----------------------------


def _s01(q) -> str:
    """The kite: how fast the string lengthens for each unit of horizontal rate."""
    first, asked = (plain_text([block]) for block in q.stem)
    height = _value(_match(r"A kite stays (\d+) meters above .*", first)[1])
    across = _value(
        _match(r"Which equation holds at the moment when \\\(x = (\d+)\\\)\?", asked)[1]
    )
    share = _rate_of(lambda t: mpmath.sqrt((across + t) ** 2 + height**2))
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        if block["tex"] == r"\frac{ds}{dt} = 0":
            holds = mathread.close(share, 0)
        else:
            found = _match(r"(\d*)\\frac\{ds\}\{dt\} = (\d*)\\frac\{dx\}\{dt\}", block["tex"])
            # ds/dt is share times dx/dt, so the equation holds when both sides match.
            holds = mathread.close(share * int(found[1] or 1), int(found[2] or 1))
        if holds:
            right.append(identifier)
    (answer,) = right
    return answer


def _s03(q) -> mpmath.mpf:
    """The trough: rebuild the depth from the volume and differentiate the surface area."""
    first, asked = (plain_text([block]) for block in q.stem)
    long, wide, tall, inflow = (
        _value(number)
        for number in _match(
            r"A water trough is (\d+) feet long\. Each end is a triangle with its point down, "
            r"(\d+) feet wide across the top and (\d+) feet deep\. Water runs in at (\d+) cubic "
            r"feet per minute\.",
            first,
        ).groups()
    )
    deep = _value(
        _match(
            r"At what rate, in square feet per minute, is the area of the water's surface "
            r"increasing when the water is (\d+) feet deep\?",
            asked,
        )[1]
    )

    def volume(h):
        return long * (wide * h / tall) * h / 2

    def depth(t):
        return mpmath.sqrt((volume(deep) + inflow * t) * 2 * tall / (long * wide))

    return _rate_of(lambda t: long * wide * depth(t) / tall)


CHECKS = {"s01": _s01, "s03": _s03}
