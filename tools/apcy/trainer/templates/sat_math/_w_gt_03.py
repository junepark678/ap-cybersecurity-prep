"""Machine checks of the hand-written questions of sat-m-gt-03 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

import math
from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import exact, says
from apcy.trainer.templates.sat_math._written import choose, equals, text


def _s10(q):
    says(
        q,
        "Which set of three lengths forms a right triangle?",
    )

    def right(c):
        a, b, long = sorted(int(x) for x in text(c).split(","))
        return a * a + b * b == long * long

    return choose(q, right)


def _s11(q):
    n = says(
        q,
        "Horizontal axis: x. Vertical axis: y. The points are (#, #), (#, #) and (#, #).",
        "What is the greatest distance between two of the points in the graph?",
    )
    values = n[-6:]
    points = [(values[i], values[i + 1]) for i in range(0, 6, 2)]
    return equals(q, max(math.dist(a, b) for a in points for b in points))


def _s12(q):
    says(
        q,
        "Slide | Height of top (m) | Distance along the ground (m) / A | # | # / B | # | # "
        "/ C | # | # / D | # | #",
        "Each slide is straight. Which slide makes the greatest angle with the level ground?",
    )
    steep = {f"Slide {name}": Fraction(int(h), int(d)) for name, h, d in q.stem[0]["rows"]}
    return choose(q, lambda c: text(c) == max(steep, key=steep.get))


def _s13(q):
    n = says(
        q,
        "The diagonals of a rhombus, a four-sided figure with equal sides, meet at right "
        "angles and cut each other in half. One diagonal is # centimeters long and the "
        "other is # centimeters long.",
        "What is the length, in centimeters, of one side of the rhombus?",
    )
    a, b = n
    return exact(math.hypot(a / 2, b / 2))


def _s14(q):
    n = says(
        q,
        "The two legs of a right triangle are # and # centimeters long.",
        "What is the sine of the smallest angle of the triangle?",
    )
    a, b = n
    return min(a, b) / exact(math.hypot(a, b))


def _s15(q):
    n = says(
        q,
        "The two legs of a right triangle are in the ratio # to #, and the hypotenuse is # "
        "inches long.",
        "What is the length, in inches, of the shorter leg?",
    )
    a, b, long = n
    return exact(a * long / math.hypot(a, b))


def _s16(q):
    says(
        q,
        "Angle \\(A\\) is an acute angle of a right triangle, and \\(\\sin A = \\cos A\\).",
        "What is the measure, in degrees, of angle \\(A\\)?",
    )
    return equals(q, math.degrees(math.atan(1)))


def _s17(q):
    n = says(
        q,
        "The labelled points are A, B, C and D. Segment AB is labelled #. Segment BC is "
        "labelled #. Segment AC has no label. Segment CD is labelled #. Segment DA has no "
        "label. Angle CBA is marked as a right angle. Angle ACD is marked as a right angle.",
        "What is the length of segment AD?",
    )
    a, b, c = n
    return exact(math.sqrt(a * a + b * b + c * c))


def _s18(q):
    n = says(
        q,
        "Horizontal axis: East (km). Vertical axis: North (km). The points are (#, #), (#, "
        "#) and (#, #).",
        "A sailing course runs straight from buoy to buoy around the three buoys in the "
        "graph. How long is one lap, in kilometers?",
    )
    ax, ay, bx, by, cx, cy = n[-6:]
    sides = [((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay))]
    return exact(sum(math.dist(p, r) for p, r in sides))


def _s19(q):
    n = says(
        q,
        "From a lookout tower, a ranger whose eyes are # meters above level ground sees a "
        "campfire on that ground. The line from the ranger's eyes to the fire makes an "
        "angle with the horizontal, a level line, and the sine of that angle is "
        "\\(\\frac{#}{#}\\).",
        "How many meters is it in a straight line from the ranger's eyes to the fire?",
    )
    height, top, bottom = n
    return Fraction(height * bottom, top)


def _s20(q):
    n = says(
        q,
        "A regular hexagon splits into six equal triangles, each with all three sides # "
        "inches long.",
        "What is the area of the hexagon, in square inches?",
    )
    (side,) = n
    return equals(q, 6 * side * side * math.sqrt(3) / 4)


def _s21(q):
    n = says(
        q,
        "A rectangular meadow is # meters wide and # meters long. A straight path crosses "
        "it from one corner to the opposite corner.",
        "How many meters shorter is the path than the walk along two sides of the meadow "
        "between the same corners?",
    )
    a, b = n
    return a + b - exact(math.hypot(a, b))


def _s22(q):
    n = says(
        q,
        "In a right triangle, the tangent of one acute angle is \\(\\frac{#}{#}\\), and "
        "the area of the triangle is # square units.",
        "What is the length of the hypotenuse?",
    )
    a, b, area = n
    k = math.sqrt(area / (a * b / 2))
    return exact(math.hypot(a, b) * k)


def _s23(q):
    n = says(
        q,
        "The labelled points are A, C, B, D and E. D lies on side AB and E lies on "
        "side AC of triangle ABC. Segment AE has no label. Segment EC has no label. "
        "Segment CB has no label. Segment BD has no label. Segment DA is labelled #. "
        "Segment DE is labelled #. Angle DEA is marked as a right angle. Angle BCA is"
        " marked as a right angle.",
        "In the figure, \\(AB = #\\). What is the length of \\(BC\\)?",
    )
    ad, de, ab = n
    return ab * de / ad


def _s24(q):
    n = says(
        q,
        "The labelled points are A, B, F and T. B lies on segment AF. Segment AB is "
        "labelled #. Segment BF has no label. Segment FT has no label. Segment TA has"
        " no label. Segment TB has no label. Angle FAT is labelled #°. Angle FBT is "
        "labelled #°. Angle BFT is marked as a right angle.",
        "TF is a lighthouse on level ground, and lengths are in meters. What is the height TF?",
    )
    base, low, high = n
    a, b = math.radians(float(low)), math.radians(float(high))
    return equals(q, float(base) / (1 / math.tan(a) - 1 / math.tan(b)))


def _s25(q):
    n = says(
        q,
        "A cone has a base radius of # centimeters and a volume of \\(#\\pi\\) cubic "
        "centimeters. The volume of a cone is \\(\\frac{#}{#}\\pi r^2 h\\).",
        "What is the slant height of the cone, the distance from its tip to a point on the "
        "edge of its base, in centimeters?",
    )
    radius, volume, *_ = n
    height = 3 * volume / radius**2
    return exact(math.hypot(radius, height))


def _s26(q):
    n = says(
        q,
        "A right triangle has a hypotenuse of length # and a perimeter of #.",
        "What is the area of the triangle?",
    )
    long, around = n
    return ((around - long) ** 2 - long**2) / 4


def _s27(q):
    n = says(
        q,
        "A four-sided figure has two parallel sides of lengths # and #. Each of its other "
        "two sides has length #.",
        "What is the area of the figure?",
    )
    short, long, leg = n
    high = math.sqrt(leg**2 - ((long - short) / 2) ** 2)
    return exact(float((short + long) / 2) * high)


def _s28(q):
    n = says(
        q,
        "A board # feet long leans against a straight dock wall, with its foot # feet from "
        "the wall. The foot then slides # feet farther from the wall, and the top slides "
        "down the wall.",
        "How many feet does the top of the board slide down?",
    )
    long, foot, slide = n
    return exact(math.sqrt(long**2 - foot**2) - math.sqrt(long**2 - (foot + slide) ** 2))


def _s29(q):
    n = says(
        q,
        "A closed box is # inches long, # inches wide and # inches high. An ant walks on "
        "the outside of the box from one bottom corner to the top corner farthest from it.",
        "What is the length, in inches, of the shortest path the ant can take?",
    )
    long, wide, high = n
    sides = (long, wide + high), (wide, long + high), (high, long + wide)
    return exact(min(math.hypot(a, b) for a, b in sides))


def _s30(q):
    n = says(
        q,
        "The labelled points are A, D, B and C. D lies on side AB of triangle ABC. "
        "Segment AD has no label. Segment DB has no label. Segment BC has no label. "
        "Segment CA has no label. Segment CD is labelled #, drawn dashed. Angle DAC "
        "is labelled #°. Angle CBD is labelled #°. Angle BDC is marked as a right "
        "angle.",
        "In triangle ABC, segment CD is a height. What is the length of AB?",
    )
    high, left, right = n[0], n[1], n[2]
    wide = sum(float(high) / math.tan(math.radians(float(a))) for a in (left, right))
    return equals(q, wide)


def _s31(q):
    n = says(
        q,
        "The labelled points are C, A, B and D. D lies on side CB of triangle ACB. "
        "Segment AC is labelled #. Segment CD has no label. Segment DB is labelled #."
        " Segment BA has no label. Segment AD has no label. Angle ACD is marked as a "
        "right angle.",
        "In right triangle ABC, \\(CB = #\\). What is the length of \\(AD\\)?",
    )
    ac, db, cb = n
    return exact(math.hypot(ac, cb - db))


CHECKS = {
    "s10": _s10,
    "s11": _s11,
    "s12": _s12,
    "s13": _s13,
    "s14": _s14,
    "s15": _s15,
    "s16": _s16,
    "s17": _s17,
    "s18": _s18,
    "s19": _s19,
    "s20": _s20,
    "s21": _s21,
    "s22": _s22,
    "s23": _s23,
    "s24": _s24,
    "s25": _s25,
    "s26": _s26,
    "s27": _s27,
    "s28": _s28,
    "s29": _s29,
    "s30": _s30,
    "s31": _s31,
}
