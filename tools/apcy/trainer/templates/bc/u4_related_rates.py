r"""Variants for Calculus BC, ``bc-u4-related-rates``.

``t1`` is a typed rate with its unit: a rectangle, a cube and a point on a curve (easy); a ladder,
two travellers and a circle or sphere (medium); a cone, a cylinder that changes in two ways, a
shadow, an angle and a distance to a curve (hard). ``t2`` asks for an answer with pi in it: a rate
from the radius (easy), a radius or depth from the volume (medium), and in a cone or where two
rates are compared (hard). ``draw`` uses the differentiation rules. ``solve`` reads the two
printed sentences, refuses any it does not know or whose units do not fit, writes the quantities
as functions of time and differentiates numerically (``mathread.derivative``). A numeric
derivative assumes the quantity is differentiable at the moment asked, which these all are.
"""

from __future__ import annotations

import itertools
import re
from fractions import Fraction
from math import isclose, isqrt
from random import Random

import mpmath

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Printed, Reject, Template, math, paragraph, plain_text
from apcy.trainer.templates.bc._shared import (
    PI,
    amount,
    chosen,
    counted,
    decimal,
    drawn,
    frac,
    match,
    operand,
    pi_term,
    rate_of,
    typed,
    work,
)

SKILL = "bc-u4-related-rates"
AUTHOR = "sonnet-5.6"  # of the templates; a blind solver is another line

# (the side of the right angle that is a, the side that is b, the hypotenuse)
TRIPLES = ((3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (7, 24, 25), (12, 16, 20))
NEGATIVE = "A negative value means that it is decreasing."


def _paren(value) -> str:
    return operand(value, decimal)


def _root(value) -> Fraction | None:
    """The square root, if it is a fraction."""
    value = Fraction(value)
    top, bottom = isqrt(value.numerator), isqrt(value.denominator)
    exact = top * top == value.numerator and bottom * bottom == value.denominator
    return Fraction(top, bottom) if exact else None


def _rate(stem: list, key, unit: str, mistakes, explanation: list, identity=None) -> Draft:
    """A typed rate, exact to at most three decimals, so it needs no tolerance."""
    key = Fraction(key)
    if key.denominator not in (1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000):
        raise Reject("an awkward rate")
    return typed(stem, key, mistakes, explanation, unit=unit, identity=identity)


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
    up = counted(u, "centimeter", "centimeters")
    down = counted(v, "centimeter", "centimeters")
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
        (
            du * dw,
            "This multiplies the two rates. The product rule gives one term for each side "
            "that changes, with the other side kept.",
            CHAIN,
        ),
        (wide * du, "One term is missing: both sides are changing.", CHAIN),
    ]
    return _rate(
        [
            "A rectangle is changing shape. " + first,
            f"At what rate, in {unit}, is its area changing when the length is {long} "
            f"centimeters and the width is {wide} centimeters? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                "Differentiate the area with the product rule, then put in the moment's values.",
                r"A = \ell w \qquad \frac{dA}{dt} = w\frac{d\ell}{dt} + \ell\frac{dw}{dt}",
                rf"\frac{{dA}}{{dt}} = {wide} \cdot {_paren(du)} + {long} \cdot {_paren(dw)} = "
                rf"{key}",
            ),
            paragraph(f"The area is changing at {amount(key, unit)}."),
        ],
    )


def _cube(rng: Random) -> Draft:
    edge = rng.randint(3, 12)
    grows = rng.random() < 0.5
    melting = (Fraction(1, 10), Fraction(1, 5), Fraction(1, 4), Fraction(1, 2))
    rate = rng.choice((1, 2, 3, 4, 5) if grows else melting)
    volume = rng.random() < 0.5
    signed = rate if grows else -rate
    if volume:
        key = 3 * edge**2 * signed
        unit, asked = "cubic centimeters per minute", "volume"
        relation = r"V = s^{3} \qquad \frac{dV}{dt} = 3s^{2}\frac{ds}{dt}"
        step = rf"\frac{{dV}}{{dt}} = 3 \cdot {edge}^{{2}} \cdot {_paren(signed)} = {decimal(key)}"
        way = 1 if grows else -1
        mistakes = [
            (
                3 * edge**2 * way,
                r"This is \(3s^{2}\) alone, an area. Multiply by the rate of the edge.",
                CHAIN,
            ),
            (
                3 * edge**2,
                r"This is \(3s^{2}\) alone, an area. Multiply by the rate of the edge.",
                CHAIN,
            ),
            (-key, "A shrinking edge has a negative rate and a growing one a positive rate.", SIGN),
            (edge**2 * signed, r"The 3 from the power rule is missing: \(3s^{2}\).", SHAPE),
            (
                edge**3 * signed,
                "This multiplies the volume itself by the rate. Differentiate the volume first.",
                FROZEN,
            ),
        ]
    else:
        key = 12 * edge * signed
        unit, asked = "square centimeters per minute", "surface area"
        relation = r"S = 6s^{2} \qquad \frac{dS}{dt} = 12s\frac{ds}{dt}"
        step = rf"\frac{{dS}}{{dt}} = 12 \cdot {edge} \cdot {_paren(signed)} = {decimal(key)}"
        way = 1 if grows else -1
        mistakes = [
            (
                12 * edge * way,
                r"This is \(12s\) alone. Multiply by the rate of the edge.",
                CHAIN,
            ),
            (12 * edge, r"This is \(12s\) alone. Multiply by the rate of the edge.", CHAIN),
            (-key, "A shrinking edge has a negative rate and a growing one a positive rate.", SIGN),
            (6 * edge * signed, r"The 2 from the power rule is missing: \(12s\).", SHAPE),
            (2 * edge * signed, "This is one face. A cube has six, all changing together.", SHAPE),
            (
                6 * edge**2 * signed,
                "This multiplies the surface area itself by the rate. Differentiate it first.",
                FROZEN,
            ),
        ]
    word = "increasing" if grows else "decreasing"
    text = (
        "A block of ice in the shape of a cube is melting"
        if not grows
        else ("On a screen, a model in the shape of a cube is being enlarged")
    )
    return _rate(
        [
            f"{text}. Each edge is {word} at {counted(rate, 'centimeter', 'centimeters')} per "
            f"minute.",
            f"At what rate, in {unit}, is the {asked} changing when each edge is {edge} "
            "centimeters long? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                f"Relate the {asked} to the edge \\(s\\), differentiate in \\(t\\), then put in "
                f"\\(s\\).",
                relation,
                step,
            ),
            paragraph(f"The {asked} is changing at {amount(key, unit)}."),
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
        (
            2 * p * rate,
            rf"The term \({mathwrite.term(b, 'x')}\) was lost: its derivative is "
            rf"\({b}\), not 0.",
            SHAPE,
        ),
        (-key, "Keep the sign of the rate of x: it says which way the point moves.", SIGN),
        (height, "This is the height of the point, not how fast it changes.", FROZEN),
    ]
    return _rate(
        [
            rf"A point moves along the curve \({curve}\). As it passes the place where "
            rf"\(x = {p}\), its x-coordinate is {word} at {amount(abs(rate), unit)}.",
            f"At what rate, in {unit}, is its y-coordinate changing at that moment? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                "Differentiate the curve with respect to time, then put in the point.",
                rf"\frac{{dy}}{{dt}} = {_paren_sum(b)}\frac{{dx}}{{dt}}",
                rf"\frac{{dy}}{{dt}} = {_paren(slope)} \cdot {_paren(rate)} = {key}",
            ),
            paragraph(f"The y-coordinate is changing at {amount(key, unit)}."),
        ],
    )


def _paren_sum(b: int) -> str:
    return rf"\left({mathwrite.linear(2, b)}\right)"


# -- medium -----------------------------------------------------------------


def _ladder(rng: Random) -> Draft:
    a, b, length = rng.choice(TRIPLES)
    foot, top = rng.choice(((a, b), (b, a)))
    rate = rng.choice((1, 2, 3, 4, Fraction(1, 2), Fraction(3, 2)))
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
            "The two distances are upside down. Solve the differentiated equation for the rate "
            "of the height.",
            SHAPE,
        ),
        (
            -Fraction(foot, length) * foot_rate,
            "The length of the ladder stands where the height of the top belongs.",
            SHAPE,
        ),
        (
            -foot_rate,
            f"The top does not move at the foot's {counted(rate, 'foot', 'feet')} per "
            "second. The two rates depend on where the ladder is.",
            FROZEN,
        ),
    ]
    return _rate(
        [
            f"A ladder {length} feet long leans against a vertical wall on level ground. Its foot "
            f"is being {action} at {counted(rate, 'foot', 'feet')} per second.",
            f"At what rate, in {unit}, is the height of the top changing when the foot is {foot} "
            "feet from the wall? " + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                rf"The foot distance \(x\) and the height \(y\) satisfy one equation at all "
                rf"times. Here "
                rf"\(y = {top}\). Differentiate it before putting in numbers that change.",
                rf"x^{{2}} + y^{{2}} = {length}^{{2}} \qquad x\frac{{dx}}{{dt}} + "
                rf"y\frac{{dy}}{{dt}} = 0",
                rf"{foot} \cdot {_paren(foot_rate)} + {top}\frac{{dy}}{{dt}} = 0 "
                rf"\quad \Rightarrow \quad \frac{{dy}}{{dt}} = {decimal(key)}",
            ),
            paragraph(f"The height of the top is changing at {amount(key, unit)}."),
        ],
    )


# the story, its traveller and the speeds in kilometers per hour that are true of one
TRAVELLERS = (
    ("Two cyclists ride on straight roads that cross at a right angle.", "cyclist", 10, 25),
    ("Two runners follow straight paths that meet at a right angle.", "runner", 7, 15),
    ("Two boats sail on courses that cross at a right angle.", "boat", 4, 24),
)


def _travellers(rng: Random) -> Draft:
    a, b, apart = rng.choice(TRIPLES[:5])
    east, north = rng.choice(((a, b), (b, a)))
    opening, who, slow, fast = rng.choice(TRAVELLERS)
    u, v = rng.randint(slow, fast), rng.randint(slow, fast)
    toward = rng.random() < 0.7  # the second one approaches the crossing
    du, dv = u, -v if toward else v
    key = Fraction(east * du + north * dv, apart)
    if not key or u == v:
        raise Reject("no change")
    unit = "kilometers per hour"
    way = "toward" if toward else "away from"
    if toward:
        signs = "The second one gets nearer to the crossing, so its rate is negative."
    else:
        signs = "Both move away from the crossing, so both rates are positive."
    mistakes = [
        (Fraction(east * u + (north * v if toward else -north * v), apart), signs, SIGN),
        (
            east * du + north * dv,
            f"This is the right-hand side of the differentiated equation. Divide by the {apart} "
            "kilometers between them.",
            CHAIN,
        ),
        (du + dv, "The speeds do not simply combine: the two move at right angles.", SHAPE),
    ]
    speed = _root(u * u + v * v)
    if speed is not None:
        fb = "Pythagoras was applied to the speeds. Apply it to the distances, then differentiate."
        mistakes.append((speed, fb, FROZEN))
    return _rate(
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
            *work(
                rf"With \(x\) east and \(y\) north of the crossing, the distance \(z\) is {apart} "
                rf"now. "
                "Differentiate the equation before using the numbers.",
                r"z^{2} = x^{2} + y^{2} \qquad z\frac{dz}{dt} = x\frac{dx}{dt} + y\frac{dy}{dt}",
                rf"{apart}\frac{{dz}}{{dt}} = {east} \cdot {du} + {north} \cdot {_paren(dv)}",
                rf"\frac{{dz}}{{dt}} = {decimal(key)}",
            ),
            paragraph(f"The distance is changing at {amount(key, unit)}."),
        ],
        identity=f"two {east} {north} {u} {du} {v} {dv}",
    )


def _sign_words(grows: bool, size: str) -> str:
    if grows:
        return f"The {size} is growing, so the radius grows too: its rate is positive."
    return f"A shrinking {size} means a shrinking radius."


def _round(rng: Random) -> Draft:
    sphere = rng.random() < 0.5
    grows = rng.random() < 0.5
    radius = rng.randint(2, 6)
    rates = (Fraction(1, 4), Fraction(1, 2), 1, 2, 3, Fraction(3, 2))
    # a snowball melts slowly
    rate = rng.choice(rates if grows or not sphere else rates[:2])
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
            rf"\frac{{dr}}{{dt}} \quad \Rightarrow \quad \frac{{dr}}{{dt}} = {decimal(signed)}"
        )
        mistakes = [
            (
                k if grows else -k,
                r"This is the number in the volume's rate. For the radius, divide by "
                r"\(4\pi r^{2}\).",
                CHAIN,
            ),
            (-signed, _sign_words(grows, "volume"), SIGN),
            (signed * 4, r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (signed * radius, r"The radius is squared in \(4\pi r^{2}\).", SHAPE),
            (
                Fraction(3 * (k if grows else -k), 4 * radius**3),
                "This divides by the volume. Differentiate first: the rate of the volume goes "
                "with the surface area.",
                FROZEN,
            ),
        ]
    else:
        text = (
            "Oil is spreading on water in a circular patch"
            if grows
            else "A circular oil slick is being skimmed up"
        )
        first = rf"{text}. Its area is {word} at \({coefficient}\) square meters per minute."
        unit, long = "meters per minute", "meters"
        relation = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = (
            rf"{mathwrite.term(k if grows else -k, PI)} = 2\pi \cdot {radius}\frac{{dr}}{{dt}} "
            rf"\quad \Rightarrow \quad \frac{{dr}}{{dt}} = {decimal(signed)}"
        )
        mistakes = [
            (
                k if grows else -k,
                r"This is the number in the area's rate. For the radius, divide by "
                r"\(2\pi r\).",
                CHAIN,
            ),
            (-signed, _sign_words(grows, "area"), SIGN),
            (signed * 2, r"The 2 of \(2\pi r\) is missing.", SHAPE),
            (signed * radius, "The radius at that moment was left out.", SHAPE),
            (
                Fraction(k if grows else -k, radius**2),
                "This divides by the area. Differentiate first: the rate of the area goes with "
                "the circumference.",
                FROZEN,
            ),
        ]
    return _rate(
        [
            first,
            f"At what rate, in {unit}, is the radius changing when the radius is {radius} {long}? "
            + NEGATIVE,
        ],
        signed,
        unit,
        mistakes,
        [
            *work(
                "Differentiate the formula in \\(t\\), then put in the radius at that moment.",
                relation,
                step,
            ),
            paragraph(f"The radius is changing at {amount(signed, unit)}."),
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
            Fraction(3 * flow, 1) / radius**2,
            "The radius was held still while the depth changed. "
            "Write it in terms of the depth before differentiating.",
            FROZEN,
        ),
        (
            Fraction(3 * flow, wide**2),
            "This holds the radius at the tank's own rim. The water's radius grows with its depth.",
            SHAPE,
        ),
        (-signed, "Water going in raises the depth and water leaving lowers it.", SIGN),
        (
            signed / 3,
            "The one third of the cone's volume was left out. It cancels the 3 from the power "
            "rule.",
            SHAPE,
        ),
        (3 * signed, "The 3 from the power rule is missing. It cancels the one third.", CHAIN),
        (
            flow / (ratio**2 * deep**3 / 3),
            "This divides by the volume of water. Differentiate the volume first.",
            FROZEN,
        ),
    ]
    return _rate(
        [
            f"A tank is an inverted cone {tall} meters deep with a radius of {wide} meters at the "
            rf"top. {action} the tank at \({coefficient}\) cubic meters per minute.",
            f"At what rate, in {unit}, is the depth of the water changing when the water is "
            f"{counted(deep, 'meter', 'meters')} deep? " + NEGATIVE,
        ],
        signed,
        unit,
        mistakes,
        [
            *work(
                "The water is a cone of the same shape, so its radius is a fixed share of its "
                r"depth \(h\). Put that in before differentiating.",
                rf"r = {mathwrite.term(ratio, 'h')} \qquad V = \frac{{1}}{{3}}\pi r^{{2}}h = "
                rf"{mathwrite.term(ratio**2 / 3, PI + ' h^{3}')}",
                rf"{mathwrite.term(flow, PI)} = {mathwrite.term(ratio**2, PI)} \cdot {deep}^{{2}}"
                rf"\frac{{dh}}{{dt}} \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {decimal(signed)}",
            ),
            paragraph(f"The depth is changing at {amount(signed, unit)}."),
        ],
    )


def _slick(rng: Random) -> Draft:
    """A cylinder whose radius and height both change: the product rule."""
    story = rng.choice(("clay", "dough", "ice"))
    if story == "clay":
        r, h = rng.randint(2, 6), rng.randint(10, 30)
        u = -rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(1, 4), Fraction(1, 2)))
        v = -2 * h * u / r
        unit, time = "centimeters per second", "second"
    else:
        r = rng.randint(4, 10)
        h = rng.randint(5, 15) if story == "dough" else rng.randint(10, 30)
        u = rng.choice((Fraction(1, 10), Fraction(1, 5), Fraction(1, 4), Fraction(1, 2)))
        v = rng.choice((Fraction(1, 2), 1, 2, 3))
        if story == "ice":
            u, v = -rng.choice((Fraction(1, 10), Fraction(1, 5))), -v  # it shrinks slowly
        unit, time = "centimeters per minute", "minute"
    q = 2 * r * h * u + r * r * v
    if story == "dough" and (q.denominator != 1 or q > 400):
        raise Reject("an awkward volume rate")
    if story == "ice" and (q.denominator != 1 or -q > 400):
        raise Reject("an awkward volume rate")
    per_radius = counted(abs(u), "centimeter", "centimeters") + f" per {time}"
    size = "height"
    if story == "clay":
        size = "length"
        first = (
            "A piece of clay is rolled on a table. It keeps the shape of a cylinder and its "
            f"volume does not change. Its radius is decreasing at {per_radius}."
        )
    else:
        thing = (
            "A lump of dough rises and keeps the shape of a cylinder."
            if story == "dough"
            else "A column of ice melts and keeps the shape of a cylinder."
        )
        word = "increasing" if q > 0 else "decreasing"
        way = "increasing" if u > 0 else "decreasing"
        first = (
            f"{thing} Its volume is {word} at \\({mathwrite.term(abs(q), PI)}\\) cubic "
            f"centimeters per {time}, and its radius is {way} at {per_radius}."
        )
    volume = r"V = \pi r^{2}h \qquad \frac{dV}{dt} = \pi\left(2rh\frac{dr}{dt} "
    volume += r"+ r^{2}\frac{dh}{dt}\right)"
    step = (
        rf"{decimal(q)} = 2 \cdot {r} \cdot {h} \cdot {_paren(u)} + {r}^{{2}}\frac{{dh}}{{dt}} "
        rf"\quad \Rightarrow \quad \frac{{dh}}{{dt}} = {decimal(v)}"
    )
    held = "The radius changes too. Differentiate the volume by the product rule."
    mistakes = [
        (q / (r * r), held, FROZEN),
        ((q - r * h * u) / (r * r), r"The 2 is missing from the derivative of \(r^{2}\).", SHAPE),
        (
            (q + 2 * r * h * u) / (r * r),
            "Keep the sign of each rate: the two parts of the product rule add.",
            SIGN,
        ),
        (
            q - 2 * r * h * u,
            r"The last step is missing: divide by \(r^{2}\).",
            CHAIN,
        ),
    ]
    if story == "clay":
        mistakes[0] = (0, held, FROZEN)
        mistakes.insert(3, (u, "The length does not change at the radius's rate.", CHAIN))
    return _rate(
        [
            first,
            f"At what rate, in {unit}, is its {size} changing when the radius is {r} centimeters "
            f"and the {size} is {h} centimeters? " + NEGATIVE,
        ],
        v,
        unit,
        mistakes,
        [
            *work(
                f"Both the radius and the {size} change, so the product rule is needed. Call the "
                rf"{size} \(h\).",
                volume,
                r"\text{Divide both sides by } \pi",
                step,
            ),
            paragraph(f"The {size} is changing at {amount(v, unit)}."),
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
            "person's feet.",
            SHAPE,
        ),
        (
            signed,
            f"This is the walking speed, {decimal(speed)} {unit}. Similar triangles give the "
            "shadow its own rate.",
            FROZEN,
        ),
        (
            Fraction(person, lamp) * signed + (signed if tip else 0),
            "The triangles were set up with the person's distance "
            "as the whole base. The lamp's base runs to the tip of the shadow.",
            SHAPE,
        ),
        (
            -key,
            "Walking away moves the tip out, and walking closer brings it in."
            if tip
            else "Walking away lengthens the shadow and walking closer shortens it.",
            SIGN,
        ),
    ]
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
    return _rate(
        [
            f"A lamp stands on a post {lamp} feet high. A person {person} feet tall walks {way} "
            f"the post on level ground at {decimal(speed)} {unit}.",
            f"At what rate, in {unit}, {asked} when the person is {distance} feet from the post?"
            + negative,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                f"{start}, similar triangles give a fixed multiple. The distance {distance} does "
                "not matter.",
                relation,
                rf"\frac{{d{base}}}{{dt}} = "
                rf"{mathwrite.number(Fraction(lamp if tip else person, lamp - person))}"
                rf" \cdot {_paren(signed)} = {decimal(key)}",
            ),
            paragraph(
                f"The tip moves at {amount(key, unit)}, positive away from the post."
                if tip
                else f"The length of the shadow is changing at {amount(key, unit)}."
            ),
        ],
        identity=f"shadow {lamp} {person} {signed} {tip}",
    )


def _angle(rng: Random) -> Draft:
    a, b, hyp = rng.choice(TRIPLES[:2])
    ten = rng.choice((10, 20, 50, 100))
    across, high = rng.choice(((a * ten, b * ten), (b * ten, a * ten)))
    far = hyp * ten
    speed = rng.choice((2, 4, 5, 8, 10))
    rising = rng.random() < 0.6
    signed = speed if rising else -speed
    key = Fraction(across * signed, far**2)
    unit = "radians per second"
    thing, motion = (
        ("balloon", "rising straight up") if rising else ("helicopter", "coming straight down")
    )
    mistakes = [
        (
            Fraction(signed, across),
            r"The \(\sec^{2}\theta\) from differentiating the tangent was left out.",
            CHAIN,
        ),
        (
            Fraction(signed, far),
            r"This uses \(\cos\theta\) once. The formula needs \(\cos^{2}\theta\).",
            SHAPE,
        ),
        (-key, "The angle grows when the object rises and shrinks when it comes down.", SIGN),
        (
            Fraction(high * signed, far**2),
            "The height stands where the distance along the ground belongs.",
            SHAPE,
        ),
        (
            Fraction(signed * far**2, across**3),
            r"\(\sec^{2}\theta\) was multiplied in instead of divided out.",
            SHAPE,
        ),
    ]
    return _rate(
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
            *work(
                rf"Relate the angle to the height \(y\), differentiate, and use "
                rf"\(\sec^{{2}}\theta = "
                rf"1 + \tan^{{2}}\theta\) with \(\tan\theta = \frac{{{high}}}{{{across}}}\).",
                rf"\tan\theta = \frac{{y}}{{{across}}} \qquad "
                rf"\sec^{{2}}\theta\frac{{d\theta}}{{dt}} = "
                rf"\frac{{1}}{{{across}}}\frac{{dy}}{{dt}}",
                rf"\frac{{d\theta}}{{dt}} = \frac{{{across} \cdot {_paren(signed)}}}"
                rf"{{{across}^{{2}} + {high}^{{2}}}} = {decimal(key)}",
            ),
            paragraph(f"The angle is changing at {amount(key, unit)}."),
        ],
        identity=f"angle {across} {high} {signed}",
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
            Fraction((x + slope) * rate, hyp),
            r"The derivative of the square root has a 2 below: "
            r"\(\frac{d}{du}\sqrt{u} = \frac{1}{2\sqrt{u}}\).",
            SHAPE,
        ),
        (
            (x + half) * rate,
            f"This is the rate of half the squared distance. Divide by the distance, {hyp} units.",
            CHAIN,
        ),
        (-key, "Keep the sign of the rate of x all the way through.", SIGN),
        (
            half * rate / y,
            "This is the rate of the y-coordinate. The question asks for the distance.",
            CHAIN,
        ),
    ]
    along = _root(1 + (half / y) ** 2)
    if along is not None:
        fb = (
            "Pythagoras was applied to the two rates. That gives the speed along the curve, not "
            "the rate of the distance."
        )
        mistakes.append((abs(rate) * along, fb, FROZEN))
    return _rate(
        [
            rf"A point moves along the curve \(y = \sqrt{{{under}}}\). As it passes "
            rf"\(({x}, {y})\), its x-coordinate is {word} at {amount(abs(rate), unit)}.",
            f"At what rate, in {unit}, is its distance from the origin changing at that moment? "
            + NEGATIVE,
        ],
        key,
        unit,
        mistakes,
        [
            *work(
                rf"On the curve the square of the distance \(D\) is a function of \(x\) alone, and "
                rf"\(D = {hyp}\) at this point.",
                rf"D^{{2}} = x^{{2}} + y^{{2}} = x^{{2}} + {_bracketed(under)}",
                rf"2D\frac{{dD}}{{dt}} = \left(2x + {slope}\right)"
                r"\frac{dx}{dt}",
                rf"2 \cdot {hyp}\frac{{dD}}{{dt}} = {_paren(2 * x + slope)} \cdot {_paren(rate)}",
                rf"\frac{{dD}}{{dt}} = {decimal(key)}",
            ),
            paragraph(f"The distance is changing at {amount(key, unit)}."),
        ],
    )


def _bracketed(tex: str) -> str:
    return rf"\left({tex}\right)"


_EASY = (_rectangle, _cube, _curve)
# A ladder gives more different questions than the others, so it is drawn less often.
_MEDIUM = (_ladder, _travellers, _travellers, _round, _round)
_HARD = (_cone, _slick, _shadow, _angle, _distance)


def _draw_typed(rng: Random, level: str) -> Draft:
    return drawn({"easy": _EASY, "medium": _MEDIUM, "hard": _HARD}[level], rng, level)


# -- t2: answers in pi ------------------------------------------------------

# Slips often give twice, a quarter of or one over another option, and a guesser who sees such a
# pair can pick from it. So the way the key stands among the pairs is drawn first.
FACTORS = (2, 3, 4, 8, 9, 16)
STANDS = {"apart from a pair": 4, "no pair": 2, "smaller": 2, "larger": 2}


def _pairs(values: list) -> list[tuple]:
    """The options that one factor, or being reciprocals, ties: (kind, larger, smaller)."""
    found = []
    for (i, a), (j, b) in itertools.permutations(enumerate(values), 2):
        found += [(f, i, j) for f in FACTORS if isclose(a, f * b)]
        if a > b and isclose(a * b, 1):
            found.append(("reciprocal", i, j))
    return found


def _stand(values: list) -> str | None:
    """How the key, ``values[0]``, stands among the pairs. None where they would give it away: it
    is in a pair that no pair of wrong options matches, or larger in one and smaller in another."""
    pairs = _pairs(values)
    keyed = [pair for pair in pairs if 0 in pair[1:]]
    others = [pair for pair in pairs if 0 not in pair[1:]]
    if not keyed:
        return "apart from a pair" if others else "no pair"
    sides = {"larger" if larger == 0 else "smaller" for _, larger, _ in keyed}
    if len(sides) > 1 or any(kind not in {other[0] for other in others} for kind, _, _ in keyed):
        return None
    return sides.pop()


def _paired(rng: Random, stem: list, key: str, mistakes, why: str, explanation: list, **more):
    """``chosen``, with three things drawn before the slips: whether the key may be the option
    that shares most with the others, its place in the order of size and its place among the
    pairs. Where the slips cannot give all three, the last drawn gives way first."""
    top = rng.random() < 0.12
    shared_order = {top: 0, not top: 1}
    place_order = {place: i for i, place in enumerate(rng.sample(range(4), 4))}
    stands = sorted(STANDS, key=lambda name: -(rng.random() ** (1 / STANDS[name])))
    stand_order = {stand: i for i, stand in enumerate(stands)}

    def prefer(values: list, formulas: list) -> tuple | None:
        stand = _stand(values)
        if stand is None:
            return None
        shared = distract.sharing([[math(tex)] for tex in formulas])
        place = sum(value < values[0] for value in values)
        return place_order[place], shared_order[shared[0] == max(shared)], stand_order[stand]

    return chosen(rng, stem, key, mistakes, why, explanation, prefer=prefer, **more)


ADDED = "This adds the rate to the radius. The rate multiplies the derivative instead."
LATER = "This is the {} one second later, not how fast it changes."
LATER_GAIN = "This is how much the {} grows in the next second, not its rate at this moment."
MISSING_RADIUS = r"The radius at that moment is missing from \({}\)."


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
        key = pi_term(2 * r * v, 1)
        formula = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = rf"\frac{{dA}}{{dt}} = 2\pi \cdot {r} \cdot {v} = {key}"
        mistakes = [
            (
                pi_term(2 * r, 1),
                f"The rate of the radius, {v} centimeters per second, is missing.",
                CHAIN,
            ),
            (
                pi_term(r * r * v, 1),
                "The area was multiplied by the rate. Differentiate the area first.",
                FROZEN,
            ),
            (
                pi_term(r * r, 1),
                "This is the area at that moment, not how fast it changes.",
                FROZEN,
            ),
            (
                pi_term(v * v, 1),
                "The rate was put where the radius goes, without differentiating.",
                FROZEN,
            ),
            (pi_term(r * v, 1), r"The 2 of \(2\pi r\) is missing.", SHAPE),
            (pi_term(2 * r * r * v, 1), r"The power drops by one: \(r^{2}\) gives \(2r\).", SHAPE),
            (pi_term(2 * r * v + v * v, 1), LATER_GAIN.format("area"), FROZEN),
            (pi_term((r + v) ** 2, 1), LATER.format("area"), FROZEN),
            (pi_term(2 * (r + v), 1), ADDED, CHAIN),
            (pi_term(2 * v, 1), MISSING_RADIUS.format(r"2\pi r"), SHAPE),
        ]
    elif shape == "sphere":
        intro = f"The radius of a spherical soap bubble grows at {v} millimeters per second."
        quantity, unit = "volume", "cubic millimeters per second"
        key = pi_term(4 * r * r * v, 1)
        formula = r"V = \frac{4}{3}\pi r^{3} \qquad \frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        step = rf"\frac{{dV}}{{dt}} = 4\pi \cdot {r}^{{2}} \cdot {v} = {key}"
        mistakes = [
            (
                pi_term(4 * r * r, 1),
                f"The rate of the radius, {v} millimeters per second, is missing.",
                CHAIN,
            ),
            (
                pi_term(Fraction(4 * r**3 * v, 3), 1),
                "The volume was multiplied by the rate. Differentiate the volume first.",
                FROZEN,
            ),
            (pi_term(Fraction(4 * r**3, 3), 1), "This is the volume, not its rate.", FROZEN),
            (
                pi_term(4 * r * r * v * 3, 1),
                r"The 3 from the power does not stay: it cancels the 3 "
                "below.",
                SHAPE,
            ),
            (
                pi_term(2 * r * v, 1),
                "This is the rate for a circle's area, not a sphere's volume.",
                SHAPE,
            ),
            (
                pi_term(4 * r**3 * v, 1),
                r"The power drops by one: \(r^{3}\) gives \(3r^{2}\).",
                SHAPE,
            ),
            (
                pi_term(Fraction(4 * ((r + v) ** 3 - r**3), 3), 1),
                LATER_GAIN.format("volume"),
                FROZEN,
            ),
            (pi_term(4 * (r + v) ** 2, 1), ADDED, CHAIN),
            (pi_term(4 * v * v, 1), "The rate was put where the radius goes.", FROZEN),
            (pi_term(4 * v, 1), MISSING_RADIUS.format(r"4\pi r^{2}"), SHAPE),
        ]
    else:
        intro = f"The radius of a spherical balloon grows at {v} centimeters per second."
        quantity, unit = "surface area", "square centimeters per second"
        key = pi_term(8 * r * v, 1)
        formula = r"S = 4\pi r^{2} \qquad \frac{dS}{dt} = 8\pi r\frac{dr}{dt}"
        step = rf"\frac{{dS}}{{dt}} = 8\pi \cdot {r} \cdot {v} = {key}"
        mistakes = [
            (
                pi_term(8 * r, 1),
                f"The rate of the radius, {v} centimeters per second, is missing.",
                CHAIN,
            ),
            (
                pi_term(4 * r * r * v, 1),
                "This is the rate of the volume. The question asks for the surface.",
                SHAPE,
            ),
            (pi_term(4 * r * r, 1), "This is the surface area, not its rate.", FROZEN),
            (
                pi_term(4 * r * v, 1),
                r"The power rule doubles \(4\pi r\): it gives \(8\pi r\).",
                SHAPE,
            ),
            (
                pi_term(2 * r * v, 1),
                "This is the rate for a flat circle, not the whole sphere.",
                SHAPE,
            ),
            (pi_term(8 * r * r * v, 1), r"The power drops by one: \(r^{2}\) gives \(2r\).", SHAPE),
            (pi_term(4 * (2 * r * v + v * v), 1), LATER_GAIN.format("surface area"), FROZEN),
            (pi_term(4 * (r + v) ** 2, 1), LATER.format("surface area"), FROZEN),
            (pi_term(8 * (r + v), 1), ADDED, CHAIN),
            (pi_term(8 * v, 1), MISSING_RADIUS.format(r"8\pi r"), SHAPE),
        ]
    return _paired(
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
            *work(r"Differentiate in \(t\), then put in the moment's radius.", formula, step),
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
        key = pi_term(Fraction(q, 4 * r * r), -1)
        formula = r"V = \frac{4}{3}\pi r^{3} \qquad \frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        step = (
            rf"{q} = 4\pi \cdot {r}^{{2}}\frac{{dr}}{{dt}} \quad \Rightarrow \quad "
            rf"\frac{{dr}}{{dt}} = {key}"
        )
        mistakes = [
            (
                pi_term(4 * r * r * q, 1),
                "The volume rate was multiplied by the surface area. It divides.",
                SHAPE,
            ),
            (
                pi_term(Fraction(3 * q, 4 * r**3), -1),
                "This divides by the volume. Differentiate first.",
                FROZEN,
            ),
            (pi_term(Fraction(q, r * r), -1), r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (pi_term(Fraction(q, 2 * r), -1), "This uses the rate of a circle's area.", SHAPE),
            (pi_term(Fraction(q, 4 * r), -1), r"The radius is squared in \(4\pi r^{2}\).", SHAPE),
            (
                pi_term(Fraction(q, 4 * r**3), -1),
                r"The power drops by one: \(r^{3}\) gives \(3r^{2}\).",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, 12 * r * r), -1),
                "The 3 from the power does not stay: it cancels the 3 below.",
                SHAPE,
            ),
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
        key = pi_term(Fraction(q, r * r), -1)
        formula = (
            rf"V = \pi \cdot {r}^{{2}}h \qquad \frac{{dV}}{{dt}} = {r * r}\pi\frac{{dh}}{{dt}}"
        )
        step = (
            rf"{q} = {r * r}\pi\frac{{dh}}{{dt}} \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {key}"
        )
        mistakes = [
            (
                pi_term(r * r * q, 1),
                "The volume rate was multiplied by the base area. It divides.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, 2 * r), -1),
                "This divides by the circumference, not the area of the base.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, r), -1),
                "The radius must be squared for the area of the base.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, r * r * tall), -1),
                "This divides by the volume of the whole bin. Only the base area links the rates.",
                FROZEN,
            ),
            (pi_term(Fraction(3 * q, r * r), -1), "A cylinder has no factor of one third.", SHAPE),
            (
                pi_term(Fraction(q, 2 * r * tall), -1),
                "This divides by the side wall of the bin. The grain rises over its base.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, tall * tall), -1),
                "This squares the height of the bin. The area of the base uses its radius.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, 2 * r * r), -1),
                r"The volume is \(\pi r^{2}h\): there is no 2 in it.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, r * tall), -1),
                "This multiplies the radius by the height. The base's area squares the radius.",
                SHAPE,
            ),
        ]
    else:
        reason = "The area rate is the circumference times the radius rate."
        intro = f"The area of a circular ink blot grows at {q} square millimeters per second."
        asked = f"radius increasing when the radius is {r} millimeters"
        unit = "millimeters per second"
        key = pi_term(Fraction(q, 2 * r), -1)
        formula = r"A = \pi r^{2} \qquad \frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        step = (
            rf"{q} = 2\pi \cdot {r}\frac{{dr}}{{dt}} \quad \Rightarrow \quad \frac{{dr}}{{dt}} = "
            rf"{key}"
        )
        mistakes = [
            (
                pi_term(2 * r * q, 1),
                "The area rate was multiplied by the circumference. It divides.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, r * r), -1),
                "This divides by the area. Differentiate first.",
                FROZEN,
            ),
            (pi_term(Fraction(q, r), -1), r"The 2 of \(2\pi r\) is missing.", SHAPE),
            (pi_term(Fraction(q, 2), -1), "The radius at that moment was left out.", SHAPE),
            (
                pi_term(Fraction(q, 2 * r), 1),
                r"\(\pi\) belongs below: it divides with the \(2r\).",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, 2 * r * r), -1),
                r"The power drops by one: \(r^{2}\) gives \(2r\).",
                SHAPE,
            ),
            (str(Fraction(q, 2 * r)), r"The \(\pi\) of \(2\pi r\) is missing.", SHAPE),
            (str(Fraction(q, r)), r"This divides by the radius alone: \(2\pi\) is missing.", SHAPE),
            (
                pi_term(Fraction(q, 4 * r), -1),
                r"The derivative of \(r^{2}\) is \(2r\): the 2 was taken twice.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, 4 * r * r), -1),
                "This uses the surface of a sphere. The blot is a flat circle.",
                SHAPE,
            ),
        ]
    words = f"At what rate, in {unit}, is the {asked}?"
    return _paired(
        rng,
        [intro, words],
        key,
        mistakes,
        f"{reason} The result is in {unit}.",
        [
            *work(
                "Differentiate the formula in \\(t\\), put in the moment, and solve for the rate.",
                formula,
                step,
            ),
            paragraph(rf"So the rate is \({key}\) {unit}."),
        ],
        identity=f"{shape} {r} {q}",  # the height of the bin does not matter
    )


UNSQUARED = "The area of the liquid's surface squares its radius."
RIM = "This divides by the rim of the liquid's surface, not by its area."
AS_DEEP = "This takes the radius of the surface to be as long as the liquid is deep."


def _cone_pi(rng: Random) -> Draft:
    """A cone filling or draining: the rate of the depth, or of the surface's radius."""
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
    fills, of_radius = rng.random() < 0.5, rng.random() < 0.5
    by_depth = q / radius**2  # pi times the rate of the depth
    value = ratio * by_depth if of_radius else by_depth
    if value.denominator > 40 or value.numerator > 200:
        raise Reject("awkward")
    cups = ("A paper cup", "Juice is poured in", "Juice drips out of the bottom")
    funnels = ("A funnel tank", "Oil is run in", "Oil drains from the bottom")
    ponds = ("A reservoir", "Rain water flows in", "Water is let out at the bottom")
    thing, pours, drains = rng.choice((cups, funnels, ponds))
    length, per, small = "centimeters", "second", "cubic centimeters"
    if thing == "A reservoir":
        length, per, small = "meters", "hour", "cubic meters"
    unit = f"{length} per {per}"
    key = pi_term(value, -1)
    if of_radius:
        asked = f"is the radius of the liquid's surface {'growing' if fills else 'shrinking'}"
        mistakes = [
            (
                pi_term(by_depth, -1),
                "This is the rate of the depth. The radius changes at its own rate.",
                CHAIN,
            ),
            (
                pi_term(q * ratio / wide**2, -1),
                "This uses the rim's radius. The liquid's radius changes with its depth.",
                SHAPE,
            ),
            (
                pi_term(Fraction(3 * q) / (2 * ratio * deep**2), -1),
                "The depth was held still. Write it in terms of the radius before differentiating.",
                FROZEN,
            ),
            (
                pi_term(Fraction(q) / (ratio * deep**2), -1),
                "The depth and the radius are tied the wrong way round.",
                SHAPE,
            ),
            (
                pi_term(q * ratio / deep**2, -1),
                "The depth was put where the radius belongs.",
                SHAPE,
            ),
            (
                pi_term(value / 3, -1),
                "The one third of the cone's volume was left out. It cancels the 3 from the "
                "power rule.",
                SHAPE,
            ),
            (
                pi_term(3 * value, -1),
                "The 3 from the power rule is missing. It cancels the one third.",
                CHAIN,
            ),
            (pi_term(q / radius, -1), UNSQUARED, SHAPE),
            (pi_term(q / (2 * radius), -1), RIM, SHAPE),
            (pi_term(Fraction(q, deep**2), -1), AS_DEEP, SHAPE),
        ]
        why = "The volume rate is the area of the liquid's surface times the depth rate, and the "
        why += f"radius follows the depth. The result is in {unit}."
        last = [
            rf"r = {mathwrite.term(ratio, 'h')} \quad \Rightarrow \quad "
            rf"\frac{{dr}}{{dt}} = {mathwrite.number(ratio)} \cdot {pi_term(by_depth, -1)} = {key}"
        ]
        closing = f"So the radius changes at \\({key}\\) {unit}."
    else:
        asked = f"is the depth {'rising' if fills else 'falling'}"
        mistakes = [
            (
                pi_term(3 * q / radius**2, -1),
                "The radius was held still. Write it in terms of the depth before differentiating.",
                FROZEN,
            ),
            (
                pi_term(Fraction(3 * q, wide**2), -1),
                "This uses the rim's radius. The liquid's radius changes with its depth.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q, wide**2), -1),
                "The liquid's surface is smaller than the rim. Use the radius at the present "
                "depth.",
                SHAPE,
            ),
            (
                pi_term(Fraction(q) / (ratio * deep**2), -1),
                "The share of the depth that gives the radius must be squared.",
                SHAPE,
            ),
            (
                pi_term(3 * q / (radius**2 * deep), -1),
                "This divides by the volume of liquid. Differentiate the volume first.",
                FROZEN,
            ),
            (
                pi_term(radius**2 * q, 1),
                "The volume rate was multiplied by the surface area. It divides.",
                SHAPE,
            ),
            (pi_term(q / radius, -1), UNSQUARED, SHAPE),
            (pi_term(q / (2 * radius), -1), RIM, SHAPE),
            (pi_term(Fraction(q, deep**2), -1), AS_DEEP, SHAPE),
        ]
        why = "The volume rate is the area of the liquid's surface times the depth rate, in "
        why += f"{unit}."
        last = []
        closing = f"So the depth changes at \\({key}\\) {unit}."
    stem = [
        f"{thing} in the shape of an inverted cone is {tall} {length} deep and has a radius of "
        f"{wide} {length} at the top. {pours if fills else drains} at {q} {small} per {per}.",
        f"At what rate, in {unit}, {asked} when the depth is {deep} {length}?",
    ]
    return _paired(
        rng,
        stem,
        key,
        mistakes,
        why,
        [
            *work(
                r"Similar triangles tie the radius of the liquid to its depth \(h\). Then "
                "differentiate the volume.",
                rf"r = {mathwrite.term(ratio, 'h')} \qquad V = "
                rf"{mathwrite.term(ratio**2 / 3, PI + ' h^{3}')}",
                rf"{q} = {mathwrite.term(ratio**2, PI)} \cdot {deep}^{{2}}\frac{{dh}}{{dt}}"
                rf" \quad \Rightarrow \quad \frac{{dh}}{{dt}} = {pi_term(by_depth, -1)}",
                *last,
            ),
            paragraph(closing),
        ],
    )


def _matched(rng: Random) -> Draft:
    """Two rates compared: the radius at which a size grows k times as fast as the radius."""
    shape = rng.choice(("circle", "volume", "surface"))

    def root(tex: str) -> str:
        return rf"\sqrt{{{tex}}}"

    def over(top, below: str) -> str:
        return rf"\frac{{{top}}}{{{below}}}"

    if shape == "circle":
        k = rng.choice((4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 30, 36, 40, 50))
        intro = "A circular ripple spreads on a pond."
        size, long, squared = "area", "centimeters", "square centimeters"
        key = pi_term(Fraction(k, 2), -1)
        equation = r"\frac{dA}{dt} = 2\pi r\frac{dr}{dt}"
        solved = rf"2\pi r = {k} \quad \Rightarrow \quad r = {key}"
        mistakes = [
            (
                pi_term(k, -1),
                rf"This solves \(\pi r^{{2}} = {k}r\). Compare the rates, not the area and the "
                "radius.",
                FROZEN,
            ),
            (
                root(over(k, PI)),
                rf"This makes the area equal to {k}. It is the area's rate that is compared.",
                FROZEN,
            ),
            (str(Fraction(k, 2)), r"The \(\pi\) of the area formula is missing.", SHAPE),
            (pi_term(Fraction(k, 2), 1), r"\(\pi\) belongs below: it divides with the 2.", SHAPE),
            (
                str(k),
                r"This solves \(r^{2} = kr\): \(\pi\) and the derivative are both "
                "missing.".replace("kr", f"{k}r"),
                FROZEN,
            ),
            (pi_term(Fraction(2, k), 1), "The equation was solved upside down.", SHAPE),
            (over(1, rf"{2 * k}\pi"), "The two rates were compared the wrong way round.", CHAIN),
            (
                pi_term(Fraction(k, 4), -1),
                r"The derivative of \(r^{2}\) is \(2r\): the 2 was taken twice.",
                SHAPE,
            ),
            (
                root(over(Fraction(k, 2), PI)),
                r"The power drops by one: \(\pi r^{2}\) gives \(2\pi r\), not \(2\pi r^{2}\).",
                SHAPE,
            ),
        ]
    elif shape == "surface":
        k = rng.choice((8, 12, 16, 20, 24, 32, 40, 48, 56, 64, 72, 80))
        intro = "A spherical soap bubble grows."
        size, long, squared = "surface area", "millimeters", "square millimeters"
        key = pi_term(Fraction(k, 8), -1)
        equation = r"\frac{dS}{dt} = 8\pi r\frac{dr}{dt}"
        solved = rf"8\pi r = {k} \quad \Rightarrow \quad r = {key}"
        mistakes = [
            (
                pi_term(Fraction(k, 4), -1),
                rf"This solves \(4\pi r^{{2}} = {k}r\). Compare the rates, not the surface and "
                "the radius.",
                FROZEN,
            ),
            (
                root(over(Fraction(k, 4), PI)),
                rf"This makes the surface equal to {k}. It is the surface's rate that is compared.",
                FROZEN,
            ),
            (pi_term(Fraction(k, 2), -1), r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (
                str(Fraction(k, 4)),
                rf"This solves \(4r^{{2}} = {k}r\): \(\pi\) and the derivative are both missing.",
                FROZEN,
            ),
            (str(Fraction(k, 8)), r"The \(\pi\) of the surface formula is missing.", SHAPE),
            (pi_term(Fraction(k, 8), 1), r"\(\pi\) belongs below: it divides with the 8.", SHAPE),
            (pi_term(Fraction(8, k), 1), "The equation was solved upside down.", SHAPE),
            (over(1, rf"{8 * k}\pi"), "The two rates were compared the wrong way round.", CHAIN),
            (
                pi_term(Fraction(k, 16), -1),
                r"The derivative of \(r^{2}\) is \(2r\): the 2 was taken twice.",
                SHAPE,
            ),
            (
                root(over(Fraction(k, 8), PI)),
                r"The power drops by one: \(4\pi r^{2}\) gives \(8\pi r\), not \(8\pi r^{2}\).",
                SHAPE,
            ),
        ]
    else:
        k = 4 * rng.randint(2, 30)
        intro = "Air is pumped into a spherical balloon."
        size, long, squared = "volume", "centimeters", "cubic centimeters"
        key = root(over(k // 4, PI))
        equation = r"\frac{dV}{dt} = 4\pi r^{2}\frac{dr}{dt}"
        solved = rf"4\pi r^{{2}} = {k} \quad \Rightarrow \quad r = {key}"
        mistakes = [
            (
                root(over(3 * k // 4, PI)),
                rf"This solves \(\frac{{4}}{{3}}\pi r^{{3}} = {k}r\). Compare the rates, not "
                "the volume and the radius.",
                FROZEN,
            ),
            (pi_term(Fraction(k, 4), -1), r"This is \(r^{2}\). Take its square root.", SHAPE),
            (
                pi_term(Fraction(3 * k, 4), -1),
                rf"This solves \(\frac{{4}}{{3}}\pi r^{{3}} = {k}r\) and stops at \(r^{{2}}\).",
                FROZEN,
            ),
            (
                root(pi_term(Fraction(k // 4, 3), -1)),
                "The 3 from the power does not stay: it cancels the 3 below.",
                SHAPE,
            ),
            (pi_term(k, -1), r"The 4 of \(4\pi r^{2}\) and the square root are missing.", SHAPE),
            (
                root(str(3 * k // 4)),
                r"This solves \(\frac{4}{3}r^{3} = " + f"{k}r" + r"\): \(\pi\) is also missing.",
                FROZEN,
            ),
            (root(over(PI, str(k // 4))), "The equation was solved upside down.", SHAPE),
            (root(str(k // 4)), r"The \(\pi\) of the volume formula is missing.", SHAPE),
            (
                root(mathwrite.term(k // 4, PI)),
                r"\(\pi\) belongs below: it divides with the 4.",
                SHAPE,
            ),
            (root(over(k, PI)), r"The 4 of \(4\pi r^{2}\) is missing.", SHAPE),
            (
                pi_term(Fraction(k, 8), -1),
                "This is where the surface, not the volume, grows that fast.",
                SHAPE,
            ),
            (
                root(pi_term(Fraction(k, 8), -1)),
                r"The derivative of \(\frac{4}{3}\pi r^{3}\) is \(4\pi r^{2}\), not "
                r"\(8\pi r^{2}\).",
                SHAPE,
            ),
            (
                pi_term(Fraction(isqrt(k // 4), 2), -1)
                if isqrt(k // 4) ** 2 == k // 4
                else frac(root(str(k // 4)), r"2\pi"),
                r"The square root covers the whole fraction, the \(4\pi\) too.",
                SHAPE,
            ),
            (
                root(over(1, rf"{4 * k}\pi")),
                "The two rates were compared the wrong way round.",
                CHAIN,
            ),
        ]
    first = (
        f"{intro} At one moment its {size}, in {squared}, is increasing {k} times as fast as its "
        f"radius, in {long}."
    )
    return _paired(
        rng,
        [first, f"What is the radius at that moment, in {long}?"],
        key,
        mistakes,
        "Differentiating gives the size's rate as a multiple of the radius's rate, and that "
        f"multiple is {k}.",
        [
            *work(
                rf"Differentiate the {size}. Its rate is {k} times \(\frac{{dr}}{{dt}}\), "
                "which then cancels.",
                equation,
                solved,
            ),
            paragraph(rf"So the radius is \({key}\) {long}."),
        ],
    )


def _draw_pi(rng: Random, level: str) -> Draft:
    families = {"easy": (_forward,), "medium": (_reverse,), "hard": (_cone_pi, _matched)}
    return drawn(families[level], rng, level)


# -- solvers: from the words, by differentiating positions and sizes --------

_N = r"(-?\d+(?:\.\d+)?)"
_NEG = re.escape(NEGATIVE)


def _value(text: str) -> mpmath.mpf:
    return mpmath.mpf(text)


def _pi_multiple(tex: str) -> mpmath.mpf:
    return mathread.read_expr(tex)()


def _fits(*pairs) -> None:
    """Refuse a print whose units, or words about one thing, do not agree."""
    for printed, expected in pairs:
        if printed != expected:
            raise ValueError(f"{printed!r} does not fit {expected!r}")


def _solve_words(q: Printed) -> mpmath.mpf:
    """The typed rate, from the two sentences."""
    first, asked = (plain_text([block]) for block in q.stem)
    with mpmath.workdps(mathread.DPS):
        return _situation(first, asked)


def _situation(first: str, asked: str) -> mpmath.mpf:
    if first.startswith("A rectangle"):
        found = match(
            r"A rectangle is changing shape\. Its length is (increasing|decreasing) at (\d+) "
            r"centimeters? per second while its width is (increasing|decreasing) at (\d+) "
            r"centimeters? per second\.",
            first,
        )
        sizes = match(
            r"At what rate, in square centimeters per second, is its area changing when the "
            rf"length is (\d+) centimeters and the width is (\d+) centimeters\? {_NEG}",
            asked,
        )
        du = _value(found[2]) * (1 if found[1] == "increasing" else -1)
        dw = _value(found[4]) * (1 if found[3] == "increasing" else -1)
        long, wide = _value(sizes[1]), _value(sizes[2])
        return rate_of(lambda t: (long + du * t) * (wide + dw * t))
    if "of a cube is" in first:
        found = match(
            r"(?:A block of ice in the shape of a cube is melting|On a screen, a model in the "
            r"shape "
            r"of a cube is being enlarged)\. Each "
            rf"edge is (increasing|decreasing) at {_N} centimeters? per minute\.",
            first,
        )
        wanted = match(
            r"At what rate, in (?:cubic|square) centimeters per minute, is the (volume|surface "
            rf"area) changing when each edge is (\d+) centimeters long\? {_NEG}",
            asked,
        )
        if ("cubic" in asked) != (wanted[1] == "volume"):
            raise ValueError("the unit does not fit the quantity")
        rate = _value(found[2]) * (1 if found[1] == "increasing" else -1)
        edge = _value(wanted[2])
        if wanted[1] == "volume":
            return rate_of(lambda t: (edge + rate * t) ** 3)
        return rate_of(lambda t: 6 * (edge + rate * t) ** 2)
    if first.startswith("A point moves"):
        if "distance from the origin" in asked:
            found = match(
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
            match(
                r"At what rate, in units per second, is its distance from the origin changing "
                rf"at that moment\? {_NEG}",
                asked,
            )
            return rate_of(lambda t: mpmath.sqrt((x0 + rate * t) ** 2 + under(x=x0 + rate * t)))
        found = match(
            r"A point moves along the curve \\\(y = (.*)\\\)\. As it passes the place where "
            r"\\\(x = (-?\d+)\\\), its x-coordinate is (increasing|decreasing) at (\d+) units? "
            r"per second\.",
            first,
        )
        match(
            rf"At what rate, in units per second, is its y-coordinate changing at that moment\? "
            rf"{_NEG}",
            asked,
        )
        curve = mathread.read_expr(found[1])
        x0 = _value(found[2])
        rate = _value(found[4]) * (1 if found[3] == "increasing" else -1)
        return rate_of(lambda t: curve(x=x0 + rate * t))
    if first.startswith("A ladder"):
        found = match(
            r"A ladder (\d+) feet long leans against a vertical wall on level ground\. Its foot "
            rf"is being (pulled away from|pushed toward) the wall at {_N} (?:foot|feet) per "
            rf"second\.",
            first,
        )
        foot = match(
            r"At what rate, in feet per second, is the height of the top changing when the foot "
            rf"is (\d+) feet from the wall\? {_NEG}",
            asked,
        )
        length, x0 = _value(found[1]), _value(foot[1])
        rate = _value(found[3]) * (1 if found[2].startswith("pulled") else -1)
        return rate_of(lambda t: mpmath.sqrt(length**2 - (x0 + rate * t) ** 2))
    if first.startswith("Two "):
        found = match(
            r"Two (?:cyclists ride on straight roads that cross|runners follow straight paths "
            r"that meet|boats sail on courses that cross) at a right angle\. One \w+ is (\d+) "
            r"kilometers east of the crossing and moving away from it at (\d+) kilometers per "
            r"hour\. The other is (\d+) kilometers north of the crossing and moving (toward|away "
            r"from) it at (\d+) kilometers per hour\.",
            first,
        )
        match(
            r"At what rate, in kilometers per hour, is the distance between them changing at "
            rf"this moment\? {_NEG}",
            asked,
        )
        east, u, north, v = (_value(found[i]) for i in (1, 2, 3, 5))
        dv = -v if found[4] == "toward" else v
        return rate_of(lambda t: mpmath.sqrt((east + u * t) ** 2 + (north + dv * t) ** 2))
    if first.startswith(("A spherical", "Oil is", "A circular")):
        found = match(
            r"(?:A spherical balloon is being inflated|A spherical snowball is melting evenly|"
            r"Oil is spreading on water in a circular patch|A circular oil slick is being skimmed "
            r"up)\. Its (volume|area) is (increasing|decreasing) at \\\((.*)\\\) (cubic "
            r"centimeters|square meters) per minute\.",
            first,
        )
        wanted = match(
            r"At what rate, in (centimeters|meters) per minute, is the radius changing when "
            rf"the radius is (\d+) (centimeters|meters)\? {_NEG}",
            asked,
        )
        long, cubed = (
            ("centimeters", "cubic centimeters")
            if found[1] == "volume"
            else ("meters", "square meters")
        )
        _fits((found[4], cubed), (wanted[1], long), (wanted[3], long))
        rate = _pi_multiple(found[3]) * (1 if found[2] == "increasing" else -1)
        r0 = _value(wanted[2])
        if found[1] == "volume":
            start = 4 * mpmath.pi * r0**3 / 3
            return rate_of(lambda t: mpmath.cbrt(3 * (start + rate * t) / (4 * mpmath.pi)))
        start = mpmath.pi * r0**2
        return rate_of(lambda t: mpmath.sqrt((start + rate * t) / mpmath.pi))
    if "keeps the shape of a cylinder" in first or "keep the shape of a cylinder" in first:
        wanted = match(
            r"At what rate, in centimeters per (second|minute), is its (length|height) changing "
            r"when the radius is (\d+) centimeters and the (length|height) is (\d+) "
            rf"centimeters\? {_NEG}",
            asked,
        )
        r0, h0 = _value(wanted[3]), _value(wanted[5])
        if first.startswith("A piece of clay"):
            found = match(
                r"A piece of clay is rolled on a table\. It keeps the shape of a cylinder and its "
                rf"volume does not change\. Its radius is decreasing at {_N} centimeters? per "
                r"second\.",
                first,
            )
            _fits((wanted[1], "second"), (wanted[2], "length"), (wanted[4], "length"))
            u, inflow = -_value(found[1]), mpmath.mpf(0)
        else:
            found = match(
                r"(?:A lump of dough rises|A column of ice melts) and keeps the shape of a "
                r"cylinder\. Its volume is (increasing|decreasing) at \\\((.*)\\\) cubic "
                r"centimeters per minute, and its radius is (increasing|decreasing) at "
                rf"{_N} centimeters? per minute\.",
                first,
            )
            _fits((wanted[1], "minute"), (wanted[2], "height"), (wanted[4], "height"))
            inflow = _pi_multiple(found[2]) * (1 if found[1] == "increasing" else -1)
            u = _value(found[4]) * (1 if found[3] == "increasing" else -1)
        start = mpmath.pi * r0**2 * h0
        return rate_of(lambda t: (start + inflow * t) / (mpmath.pi * (r0 + u * t) ** 2))
    if first.startswith("A tank"):
        found = match(
            r"A tank is an inverted cone (\d+) meters deep with a radius of (\d+) meters at the "
            r"top\. (Water is pumped into|Water drains from the bottom of) the tank at "
            r"\\\((.*)\\\) cubic meters per minute\.",
            first,
        )
        wanted = match(
            r"At what rate, in meters per minute, is the depth of the water changing when the "
            rf"water is (\d+) meters? deep\? {_NEG}",
            asked,
        )
        tall, wide, deep = _value(found[1]), _value(found[2]), _value(wanted[1])
        if deep >= tall:
            raise ValueError("the water is deeper than the tank")
        rate = _pi_multiple(found[4]) * (1 if found[3].startswith("Water is pumped") else -1)

        def volume(h):
            return mpmath.pi * (wide * h / tall) ** 2 * h / 3

        start = volume(deep)
        return rate_of(
            lambda t: mpmath.cbrt((start + rate * t) * 3 * tall**2 / (mpmath.pi * wide**2))
        )
    if first.startswith("A lamp"):
        found = match(
            r"A lamp stands on a post (\d+) feet high\. A person (\d+) feet tall walks (away "
            rf"from|toward) the post on level ground at {_N} feet per second\.",
            first,
        )
        wanted = match(
            r"At what rate, in feet per second, (is the tip of the shadow moving, measured from "
            r"the post,|is the length of the shadow changing) when the person is (\d+) feet from "
            r"the post\? A negative value means that it is (moving toward the post|decreasing)\.",
            asked,
        )
        _fits((wanted[3], "moving toward the post" if "tip" in wanted[1] else "decreasing"))
        lamp, person, x0 = _value(found[1]), _value(found[2]), _value(wanted[2])
        rate = _value(found[4]) * (1 if found[3] == "away from" else -1)

        def tip(t):
            x = x0 + rate * t
            # The ray from the lamp over the head meets the ground here.
            return x * lamp / (lamp - person)

        if "tip" in wanted[1]:
            return rate_of(tip)
        return rate_of(lambda t: tip(t) - (x0 + rate * t))
    if first.startswith("An observer"):
        found = match(
            r"An observer stands on level ground (\d+) meters from the point directly below a "
            r"(balloon|helicopter) that is (rising straight up|coming straight down) at "
            r"(\d+) "
            r"meters per second\.",
            first,
        )
        wanted = match(
            r"At what rate, in radians per second, is the angle of elevation changing when the "
            rf"(?:balloon|helicopter) is (\d+) meters above the ground\? {_NEG}",
            asked,
        )
        across, high = _value(found[1]), _value(wanted[1])
        rate = _value(found[4]) * (1 if found[3].startswith("rising") else -1)
        return rate_of(lambda t: mpmath.atan((high + rate * t) / across))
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
    if "times as fast" in first:
        return _matched_radius(first, asked)
    if "ripple" in first or "soap bubble" in first or re.search(r"balloon grows", first):
        found = match(
            r"(A stone lands in a pond, and the radius of the circular ripple|The radius of a "
            r"spherical soap bubble|The radius of a spherical balloon) grows at (\d+) "
            r"(centimeters|millimeters) per second\.",
            first,
        )
        wanted = match(
            r"At what rate, in (square|cubic) (centimeters|millimeters) per second, is the "
            r"(area inside the ripple|volume|surface area) increasing when the radius is (\d+) "
            r"(centimeters|millimeters)\?",
            asked,
        )
        about, long, power = {
            "area inside the ripple": ("ripple", "centimeters", "square"),
            "volume": ("bubble", "millimeters", "cubic"),
            "surface area": ("balloon", "centimeters", "square"),
        }[wanted[3]]
        if about not in found[1]:
            raise ValueError("the quantity belongs to another story")
        _fits((found[3], long), (wanted[1], power), (wanted[2], long), (wanted[5], long))
        rate, r0 = _value(found[2]), _value(wanted[4])
        size = {
            "area inside the ripple": lambda r: mpmath.pi * r**2,
            "volume": lambda r: 4 * mpmath.pi * r**3 / 3,
            "surface area": lambda r: 4 * mpmath.pi * r**2,
        }[wanted[3]]
        return rate_of(lambda t: size(r0 + rate * t))
    if first.startswith("Air is pumped"):
        found = match(
            r"Air is pumped into a spherical balloon at (\d+) cubic centimeters per second\.", first
        )
        wanted = match(
            r"At what rate, in centimeters per second, is the radius increasing when the radius "
            r"is (\d+) centimeters\?",
            asked,
        )
        q, r0 = _value(found[1]), _value(wanted[1])
        start = 4 * mpmath.pi * r0**3 / 3
        return rate_of(lambda t: mpmath.cbrt(3 * (start + q * t) / (4 * mpmath.pi)))
    if first.startswith("Grain pours"):
        found = match(
            r"Grain pours into an upright cylindrical bin of radius (\d+) feet at (\d+) cubic "
            r"feet per minute\. The bin is \d+ feet tall\.",
            first,
        )
        match(r"At what rate, in feet per minute, is the depth of the grain increasing\?", asked)
        radius, q = _value(found[1]), _value(found[2])
        return rate_of(lambda t: q * t / (mpmath.pi * radius**2))
    if first.startswith("The area of a circular ink blot"):
        found = match(
            r"The area of a circular ink blot grows at (\d+) square millimeters per second\.", first
        )
        wanted = match(
            r"At what rate, in millimeters per second, is the radius increasing when the radius "
            r"is (\d+) millimeters\?",
            asked,
        )
        q, r0 = _value(found[1]), _value(wanted[1])
        start = mpmath.pi * r0**2
        return rate_of(lambda t: mpmath.sqrt((start + q * t) / mpmath.pi))
    found = match(
        r"(A paper cup|A funnel tank|A reservoir) in the shape of an inverted cone is (\d+) "
        r"(centimeters|meters) deep and has a radius of (\d+) (centimeters|meters) at the "
        r"top\. (Juice is poured in|Juice drips out of the bottom|Oil is run in|Oil drains from "
        r"the bottom|Rain water flows in|Water is let out at the bottom) at (\d+) cubic "
        r"(centimeters|meters) per (second|hour)\.",
        first,
    )
    wanted = match(
        r"At what rate, in (centimeters|meters) per (second|hour), is (the depth|the radius of "
        r"the liquid's surface) (rising|falling|growing|shrinking) when the depth is (\d+) "
        r"(centimeters|meters)\?",
        asked,
    )
    long, per = ("meters", "hour") if found[1] == "A reservoir" else ("centimeters", "second")
    _fits(*((unit, long) for unit in (found[3], found[5], found[8], wanted[1], wanted[6])))
    _fits((found[9], per), (wanted[2], per))
    fills = found[6] in ("Juice is poured in", "Oil is run in", "Rain water flows in")
    of_radius = wanted[3] != "the depth"
    _fits(
        (
            wanted[4],
            {
                (True, False): "rising",
                (False, False): "falling",
                (True, True): "growing",
                (False, True): "shrinking",
            }[fills, of_radius],
        )
    )
    tall, wide, q, deep = (_value(v) for v in (found[2], found[4], found[7], wanted[5]))
    if deep >= tall:
        raise ValueError("the depth is more than the cone holds")
    start = mpmath.pi * (wide * deep / tall) ** 2 * deep / 3

    def depth(t):
        volume = start + (q if fills else -q) * t
        return mpmath.cbrt(volume * 3 * tall**2 / (mpmath.pi * wide**2))

    rate = rate_of((lambda t: wide * depth(t) / tall) if of_radius else depth)
    return abs(rate)


def _matched_radius(first: str, asked: str) -> mpmath.mpf:
    """The radius at which the size's derivative is k times the radius's."""
    found = match(
        r"(A circular ripple spreads on a pond|A spherical soap bubble grows|Air is pumped into a "
        r"spherical balloon)\. At one moment its (area|surface area|volume), in (square|cubic) "
        r"(centimeters|millimeters), is increasing (\d+) times as fast as its radius, in "
        r"(centimeters|millimeters)\.",
        first,
    )
    wanted = match(r"What is the radius at that moment, in (centimeters|millimeters)\?", asked)
    story, power, long = {
        "area": ("ripple", "square", "centimeters"),
        "surface area": ("bubble", "square", "millimeters"),
        "volume": ("balloon", "cubic", "centimeters"),
    }[found[2]]
    if story not in found[1]:
        raise ValueError("the quantity belongs to another story")
    _fits((found[3], power), (found[4], long), (found[6], long), (wanted[1], long))
    size = {
        "area": lambda r: mpmath.pi * r**2,
        "surface area": lambda r: 4 * mpmath.pi * r**2,
        "volume": lambda r: 4 * mpmath.pi * r**3 / 3,
    }[found[2]]
    k = _value(found[5])
    return mathread.root(lambda r: mathread.derivative(size, r) - k, mpmath.mpf("0.01"), 100)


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
    story = (
        r"A kite drifts away, staying (\d+) meters above the hand that holds its straight "
        r"string\. Let \\\(x\\\) be the horizontal distance to the kite and \\\(s\\\) the length "
        r"of "
        r"string out, both in meters\."
    )
    height = _value(match(story, first)[1])
    across = _value(match(r"Which equation holds at the moment when \\\(x = (\d+)\\\)\?", asked)[1])
    share = rate_of(lambda t: mpmath.sqrt((across + t) ** 2 + height**2))
    right = []
    for identifier, content in q.options.items():
        (block,) = content
        if block["tex"] == r"\frac{ds}{dt} = 0":
            holds = mathread.close(share, 0)
        else:
            found = match(r"(\d*)\\frac\{ds\}\{dt\} = (\d*)\\frac\{dx\}\{dt\}", block["tex"])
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
        for number in match(
            r"A water trough is (\d+) feet long\. Each end is a triangle with its point down, "
            r"(\d+) feet wide across the top and (\d+) feet deep\. Water runs in at (\d+) cubic "
            r"feet per minute\.",
            first,
        ).groups()
    )
    deep = _value(
        match(
            r"At what rate, in square feet per minute, is the area of the water's surface "
            r"increasing when the water is (\d+) feet deep\?",
            asked,
        )[1]
    )

    def volume(h):
        return long * (wide * h / tall) * h / 2

    def depth(t):
        return mpmath.sqrt((volume(deep) + inflow * t) * 2 * tall / (long * wide))

    return rate_of(lambda t: long * wide * depth(t) / tall)


CHECKS = {"s01": _s01, "s03": _s03}
