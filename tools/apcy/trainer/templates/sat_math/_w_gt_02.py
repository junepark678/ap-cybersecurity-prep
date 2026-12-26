"""Machine checks of the hand-written questions of sat-m-gt-02 added for issue #621.

Each reads every block of its question with a full match and works the answer out another way
than the explanation does.
"""

from __future__ import annotations

from fractions import Fraction

from apcy.trainer.templates.sat_math._measure import says, walk
from apcy.trainer.templates.sat_math._written import choose, equals, text


def _s09(q):
    n = says(
        q,
        "Three rays, to A, B and C, start at one point. The angle between the rays to A "
        "and B is labelled #°. The angle between the rays to B and C is labelled #°. The "
        "angle between the rays to C and A is labelled x°.",
        "Three rays start at one point, as shown. What is the value of \\(x\\)?",
    )
    a, b = n
    return 360 - a - b


def _s10(q):
    says(
        q,
        "All six sides of a hexagon have the same length, and all six of its angles have "
        "the same measure.",
        "What is the measure, in degrees, of one of its interior angles?",
    )
    return equals(q, Fraction((6 - 2) * 180, 6))


def _s11(q):
    says(
        q,
        "Which set of three lengths can be the sides of a triangle?",
    )

    def works(c):
        a, b, long = sorted(int(x) for x in text(c).split(","))
        return a + b > long

    return choose(q, works)


def _s12(q):
    n = says(
        q,
        "Two angles of a triangle measure \\(#^\\circ\\) and \\(#^\\circ\\).",
        "What kind of triangle is it?",
    )
    a, b = n
    third = 180 - a - b
    largest = max(a, b, third)
    kind = "A right" if largest == 90 else "An acute" if largest < 90 else "An obtuse"
    return choose(q, lambda c: text(c) == f"{kind} triangle")


def _s13(q):
    n = says(
        q,
        "The labelled points are E, A, B, C and D. E lies on segment AD and on "
        "segment BC. Segment AE has no label. Segment ED has no label. Segment BE has"
        " no label. Segment EC has no label. Segment AB has no label. Segment CD has "
        "no label. Angle BAE is labelled #°. Angle ABE is labelled #°. Angle DCE is "
        "labelled #°. Angle CDE is labelled x°.",
        "Segments AD and BC cross at point E. What is the value of \\(x\\)?",
    )
    a, b, c = n
    return a + b - c


def _s14(q):
    n = says(
        q,
        "At the same time of day, a student who is # feet tall casts a shadow # feet long, "
        "and a flagpole casts a shadow # feet long. The ground is level.",
        "How tall is the flagpole, in feet?",
    )
    tall, short, long = n
    return tall / short * long


def _s15(q):
    n = says(
        q,
        "One angle of an isosceles triangle measures \\(#^\\circ\\).",
        "What is the measure, in degrees, of one of the other angles?",
    )
    (angle,) = n
    return equals(q, (180 - angle) / 2)


def _s16(q):
    n = says(
        q,
        "The labelled points are A, B and V. The top line through A is parallel to the "
        "bottom line through B. Segments AV and VB join them, and V lies between the lines, "
        "to the right of both A and B. The angle at A between AV and the part of the top "
        "line to the right of A is labelled #°. The angle at B between BV and the part of "
        "the bottom line to the right of B is labelled #°. Angle AVB is labelled x°.",
        "The top line and the bottom line are parallel. What is the value of \\(x\\)?",
    )
    a, b = n
    return a + b


def _s17(q):
    n = says(
        q,
        "The labelled points are P, Q and R. The line through P is parallel to the line "
        "through Q and R, and Q is to the left of R. The angle between the top line and PQ, "
        "on the left of P, is labelled #°. Angle PRQ is labelled #°. Angle QPR is "
        "labelled x°.",
        "The top line through P is parallel to the line through Q and R. What is the value "
        "of \\(x\\)?",
    )
    a, b = n
    return 180 - a - b


def _s18(q):
    n = says(
        q,
        "The interior angles of a five-sided figure measure \\(#^\\circ\\), "
        "\\(#^\\circ\\), \\(x^\\circ\\), \\(x^\\circ\\) and \\(x^\\circ\\).",
        "What is the value of \\(x\\)?",
    )
    a, b, *_ = n
    return Fraction(540 - a - b, 3)


def _s19(q):
    n = says(
        q,
        "The labelled points are A, B, C, D and E. D lies on side AB and E lies on "
        "side AC of triangle ABC. Segment AD is labelled #. Segment DB is labelled #."
        " Segment BC has no label. Segment CE has no label. Segment EA is labelled #."
        " Segment DE has no label. Angle ADE is labelled y°. Angle ECB is labelled "
        "y°.",
        "In the figure, the two angles marked \\(y^\\circ\\) have the same measure. \\(AB "
        "= #\\). What is the length of \\(AC\\)?",
    )
    ad, db, ae, *_ = n
    whole = n[-1]
    return ad * whole / ae


def _s20(q):
    says(
        q,
        "Triangle | First angle | Second angle / P | #° | #° / Q | #° | #° / R | #° | #° / "
        "S | #° | #°",
        "The table gives two angles of each of four triangles. Which two triangles are similar?",
    )
    full = {}
    for name, first, second in q.stem[0]["rows"]:
        a, b = int(first[:-1]), int(second[:-1])
        full[name] = sorted([a, b, 180 - a - b])

    def same(c):
        a, b = text(c).split(" with ")
        return full[a] == full[b]

    return choose(q, same)


def _s21(q):
    n = says(
        q,
        "The labelled points are E, A, B, C and D. E lies on segment AC and on "
        "segment BD. Segment AB is labelled #. Segment AE has no label. Segment BE "
        "has no label. Segment EC has no label. Segment ED has no label. Segment CD "
        "has no label.",
        "Segments AC and BD bisect each other at E, so each is cut into two equal halves. "
        "\\(AC = #\\) and \\(BD = #\\). What is the perimeter of triangle CDE?",
    )
    ab, ac, bd = n
    return ab + ac / 2 + bd / 2


def _s22(q):
    n = says(
        q,
        "In triangle ABC, angle A measures \\(#^\\circ\\) and angle C measures "
        "\\(#^\\circ\\). Segment BD cuts angle ABC into two equal angles, and D lies on "
        "side AC.",
        "What is the measure, in degrees, of angle BDC?",
    )
    a, c = n
    return 180 - c - (180 - a - c) / 2


def _s23(q):
    n = says(
        q,
        "Each exterior angle of a polygon with equal sides and equal angles measures "
        "\\(#^\\circ\\).",
        "How many sides does the polygon have?",
    )
    (turn,) = n
    return 360 / turn


def _s24(q):
    n = says(
        q,
        "The labelled points are P and Q. Line r passes through P, line s passes through "
        "Q, and line t passes through both. The angle at P between r and t, below r and to "
        "the right of t, is labelled p°. The angle at Q between s and t, above s and to "
        "the left of t, is labelled q°.",
        "In the figure, \\(p = x + #\\) and \\(q = #x + #\\). For what value of \\(x\\) "
        "are lines r and s parallel?",
    )
    a, c, b = n[-3:]
    return walk(lambda x: x + float(a) - float(c) * x - float(b), 0, 100)


def _s25(q):
    n = says(
        q,
        "The labelled points are B, C, A and D. The segments form the closed outline BACD. "
        "The outline turns inward at D. Segment AB has no label. Segment BD has no label. "
        "Segment DC has no label. Segment CA has no label. Angle BAC is labelled #°. Angle "
        "ABD is labelled x°. Angle DCA is labelled #°. Angle BDC is labelled #°.",
        "The figure shows the four-sided shape ABDC, whose corner D points into it. What "
        "is the value of \\(x\\)?",
    )
    a, c, d = n
    return d - a - c


def _s26(q):
    n = says(
        q,
        "To find the height of a lamppost, a student lays a small mirror flat on level "
        "ground # feet from the foot of the post. Standing # feet beyond the mirror, on "
        "the side away from the post, the student sees the top of the post in the mirror. "
        "The student's eyes are # feet above the ground, and the angle of sight to the "
        "mirror equals the angle from the mirror to the post.",
        "How tall is the lamppost, in feet?",
    )
    post, beyond, eyes = n
    return eyes / beyond * post


def _s27(q):
    n = says(
        q,
        "The labelled points are A, B, C, D and E. E lies on segment AC and on "
        "segment BD. Segment AB is labelled #. Segment BC has no label. Segment CD is"
        " labelled #. Segment DA has no label. Segment AE has no label. Segment EC "
        "has no label. Segment BE has no label. Segment ED has no label.",
        "Sides AB and CD are parallel, and the diagonals meet at E. The area of triangle "
        "ABE is #. What is the area of ABCD?",
    )
    ab, cd, area = n
    return area * (ab + cd) ** 2 / ab**2


def _s28(q):
    says(
        q,
        "ABCD is a square. Triangle ABE has three equal sides and lies outside the square, "
        "on side AB.",
        "What is the measure, in degrees, of angle ADE?",
    )
    return Fraction(180 - (90 + 60), 2)


def _s29(q):
    n = says(
        q,
        "In triangle ABC, angle A measures \\(#^\\circ\\). The segments that cut angles B "
        "and C into equal halves meet at point I inside the triangle.",
        "What is the measure, in degrees, of angle BIC?",
    )
    (a,) = n
    return 180 - (180 - a) / 2


def _s30(q):
    n = says(
        q,
        "In triangle ABC, point D is on side AB, point E is on side AC, and DE is parallel "
        "to BC. The area of triangle ADE is #, the area of the four-sided figure DBCE is "
        "#, and \\(DE = #\\).",
        "What is the length of \\(BC\\)?",
    )
    small, rest, side = n
    return walk(lambda bc: (bc / float(side)) ** 2 - float((small + rest) / small), 1, 100)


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
}
