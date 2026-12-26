"""Machine checks of the hand-written questions of sat-m-gt-01 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

import math
from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import says
from apcy.trainer.templates.sat_math._written import choose, equals, same_as, text


def _s09(q):
    n = says(
        q,
        "The labelled points are A, B, C and D. D lies on segment AB. Segment AB is "
        "labelled #. Segment BC is labelled #. Segment CA is labelled #. Segment CD "
        "is labelled #, drawn dashed. Angle BDC is marked as a right angle.",
        "In the figure, all lengths are in centimeters. What is the area of triangle ABC, "
        "in square centimeters?",
    )
    base, _, _, height = n
    return base * height / 2


def _s10(q):
    n = says(
        q,
        "The labelled points are A, B, C, D and E. E lies on segment AB. Segment AB "
        "is labelled #. Segment BC is labelled #. Segment CD is labelled #. Segment "
        "DA has no label. Segment CE is labelled #, drawn dashed. Angle BEC is marked"
        " as a right angle.",
        "The figure shows a stage floor whose sides AB and CD are parallel. Lengths are in "
        "meters. What is the area of the floor, in square meters?",
    )
    base, _, top, height = n
    return (base + top) * height / 2


def _s11(q):
    n = says(
        q,
        "A box of chocolate is a prism whose two ends are triangles. Each end has an area "
        "of # square centimeters, and the box is # centimeters long.",
        "What is the volume of the box, in cubic centimeters?",
    )
    end, long = n
    return end * long


def _s12(q):
    n = says(
        q,
        "A playground surface is a rectangle # feet long and # feet wide. It will be "
        "covered with rubber that is priced by the square yard. One yard is # feet.",
        "How many square yards of surface are there?",
    )
    long, wide, _ = n
    return (long / 3) * (wide / 3)


def _s13(q):
    says(
        q,
        "Aquarium | Length (cm) | Width (cm) | Height (cm) / A | # | # | # / B | # | # | # "
        "/ C | # | # | # / D | # | # | #",
        "Each aquarium is a rectangular box. Which aquarium holds the most water when full?",
    )
    rows = q.stem[0]["rows"]
    size = {f"Aquarium {r[0]}": int(r[1]) * int(r[2]) * int(r[3]) for r in rows}
    return choose(q, lambda c: text(c) == max(size, key=size.get))


def _s14(q):
    n = says(
        q,
        "A paper cone and a drinking glass shaped like a cylinder have the same radius and "
        "the same height. The glass holds # cubic centimeters.",
        "How many cubic centimeters does the cone hold?",
    )
    (glass,) = n
    return equals(q, glass / 3)


def _s15(q):
    n = says(
        q,
        "The labelled points are A, B, C, D and O. ABCD is a square. Segment AB is "
        "labelled #. The circle with center O touches all four sides of the square.",
        "What is the area of the region inside the square and outside the circle?",
    )
    (side,) = n
    return equals(q, side**2 - math.pi * (side / 2) ** 2)


def _s16(q):
    n = says(
        q,
        "A dance floor is a rectangle # meters long and # meters wide with a half circle "
        "joined to one of its #-meter sides. The half circle's diameter is that whole side.",
        "What is the distance around the floor, in meters?",
    )
    long, wide, _ = n
    return equals(q, 2 * long + wide + math.pi * wide / 2)


def _s17(q):
    n = says(
        q,
        "Horizontal axis: x. Vertical axis: y. The points are (#, #), (#, #) and (#, #).",
        "The three points in the graph are the corners of a triangle. What is the area of "
        "the triangle, in square units?",
    )
    ax, ay, bx, by, cx, cy = n[-6:]
    return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2


def _s18(q):
    n = says(
        q,
        "A room is # feet long, # feet wide and # feet high. Its four walls will be "
        "painted, but not the ceiling or floor. A door and a window, # square feet in all, "
        "are not painted. One can of paint covers # square feet.",
        "What is the least number of cans that will be enough?",
    )
    long, wide, high, gap, cover = n
    return Fraction(math.ceil((2 * (long + wide) * high - gap) / cover))


def _s19(q):
    n = says(
        q,
        "A solid prism has two ends that are right triangles with side lengths #, # and # "
        "inches. The prism is # inches long.",
        "What is the total surface area of the prism, in square inches?",
    )
    a, b, c, long = n
    return a * b + (a + b + c) * long


def _s20(q):
    n = says(
        q,
        "A concrete pipe section is a cylinder # feet long with a round hole through its "
        "whole length. The outer radius is # feet, and the radius of the hole is # feet. "
        "The volume of concrete is \\(k\\pi\\) cubic feet.",
        "What is the value of \\(k\\)?",
    )
    long, outer, inner = n
    return (outer**2 - inner**2) * long


def _s21(q):
    n = says(
        q,
        "A mailbox is a rectangular box # inches long, # inches wide and # inches high, "
        "topped by half of a cylinder. The half cylinder is # inches long, and its flat "
        "face covers the top of the box.",
        "Which expression gives the volume of the mailbox, in cubic inches?",
    )
    long, wide, high, _ = n
    return equals(q, long * wide * high + math.pi * (wide / 2) ** 2 * long / 2)


def _s22(q):
    n = says(
        q,
        "A metal ball of radius # centimeters is melted and poured into cone molds. Each "
        "cone has a radius of # centimeter and a height of # centimeters. No metal is lost.",
        "The volume of a sphere is \\(\\frac{#}{#}\\pi r^3\\), and the volume of a cone is "
        "\\(\\frac{#}{#}\\pi r^2 h\\). How many cones can be filled?",
    )
    ball, cone, high, *_ = n
    return Fraction(4, 3) * ball**3 / (Fraction(1, 3) * cone**2 * high)


def _s23(q):
    n = says(
        q,
        "Horizontal axis: Depth of water (cm). Vertical axis: Volume of water (liters). "
        "Volume by depth of water (cm): #: #; #: #; #: #; #: #.",
        "The graph is for a tank shaped like a rectangular box that is # centimeters long. "
        "One liter is # cubic centimeters. What is the width of the tank, in centimeters?",
    )
    *pairs, long, per = n
    depth, liters = pairs[-2], pairs[-1]
    return liters * per / (long * depth)


def _s24(q):
    n = says(
        q,
        "A rectangle has a perimeter of # inches, and each of its diagonals is # inches long.",
        "What is the area of the rectangle, in square inches?",
    )
    around, diagonal = n
    return ((around / 2) ** 2 - diagonal**2) / 2


def _s25(q):
    n = says(
        q,
        "The labelled points are A, B, C and D. ABCD is a square. A circle is centered at "
        "each of A, B, C and D. The radius of the circle centered at A is labelled #. "
        "Circles on neighboring corners touch at the middle of a side.",
        "The four circles have equal radii, and neighbors touch at the middle of a side of "
        "square ABCD. What is the area of the region inside the square and outside all "
        "four circles?",
    )
    (radius,) = n
    return equals(q, (2 * radius) ** 2 - math.pi * radius**2)


def _s26(q):
    n = says(
        q,
        "A tank with a base # centimeters by # centimeters holds water # centimeters deep. "
        "A solid metal cube with edges of # centimeters is set flat on the bottom. No "
        "water spills.",
        "How deep is the water now, in centimeters?",
    )
    long, wide, deep, edge = n
    water = long * wide * deep
    around = water / (long * wide - edge**2)
    return around if around < edge else (water + edge**3) / (long * wide)


def _s27(q):
    n = says(
        q,
        "A rectangular sheet of metal is # inches by # inches. A square with side \\(x\\) "
        "inches is cut from each corner, and the sides are folded up to make an open box.",
        "Which expression gives the volume of the box, in cubic inches?",
    )
    long, wide = n[:2]
    return same_as(q, lambda x: x * (long - 2 * x) * (wide - 2 * x), "x")


def _s28(q):
    n = says(
        q,
        "A cone-shaped paper cup is held with its point down. Water fills it to half its "
        "height, and that water is # milliliters.",
        "How many more milliliters of water will fill the cup to the top?",
    )
    (half,) = n
    return half * 2**3 - half


def _s29(q):
    n = says(
        q,
        "The labelled points are A, B, C, D, P, Q, R and S. P lies on side AB, Q on "
        "side BC, R on side CD and S on side DA of ABCD. Going round from A, each "
        "side is split into a longer part and then a shorter part. These are AP and "
        "PB, BQ and QC, CR and RD, and DS and SA. Segments PQ, QR, RS and SP join the"
        " four points. Segment AP is labelled #. Segment PB is labelled #. Segment BQ"
        " is labelled #. Segment QC is labelled #. Segment CR has no label. Segment "
        "RD has no label. Segment DS has no label. Segment SA has no label. Segment "
        "PQ has no label. Segment QR has no label. Segment RS has no label. Segment "
        "SP has no label. Angle PAS is marked as a right angle. Angle QBP is marked "
        "as a right angle. Angle RCQ is marked as a right angle. Angle SDR is marked "
        "as a right angle.",
        "ABCD is a square. Each of its sides is split into parts of # and # in the same "
        "turning order, as the figure shows for two sides. What is the area of PQRS?",
    )
    a, b, c, d, e, f = n
    assert a == c == e and b == d == f
    return (a + b) ** 2 - 2 * a * b


def _s30(q):
    n = says(
        q,
        "If a rectangle's length is increased by # meters and its width is decreased by # "
        "meters, its area does not change. If instead its length is decreased by # meters "
        "and its width is increased by # meters, its area also does not change.",
        "What is the area of the rectangle, in square meters?",
    )
    a, b, c, d = n
    for w in range(1, 100):
        long = (a * w - a * b) / b
        if (long - c) * (w + d) == long * w:
            return long * w
    raise ValueError("no rectangle")


def _s31(q):
    n = says(
        q,
        "A paper label is a rectangle # centimeters long and # centimeters high. It wraps "
        "exactly once around the side of a can, meeting edge to edge, and is as tall as "
        "the can.",
        "What is the volume of the can, in cubic centimeters?",
    )
    around, high = n
    return equals(q, math.pi * (float(around) / (2 * math.pi)) ** 2 * float(high))


CHECKS = {
    "s09": _s09,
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
