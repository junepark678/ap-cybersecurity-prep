r"""Variants for Calculus BC, ``bc-u9-polar-area-between``: areas between two polar curves.

``t1`` asks which integral is the area of a region named in words: inside one curve and outside
the other (easy), and the four regions of a circle and a cardioid, where the circle is centred at
the pole (medium) or passes through it and ends before the cardioid does (hard). The four related
regions share their answers. ``t2`` asks for a number: a ring sector or the strip between two
spirals (easy), a disc less a smaller disc through the pole, or the first angle at which two
curves agree (medium), and the regions of the hard forms (hard). ``draw`` uses the limits and
closed forms of each family.

The solvers read only the printed question. They measure how far each curve's region reaches along
every ray and integrate that.
"""

from __future__ import annotations

import re
from fractions import Fraction
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Template,
    math,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import Asked, Row, asked, pi_times, square
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, typed, unprinted, work

SKILL = "bc-u9-polar-area-between"
AUTHOR = "sonnet-5.6"

WHICH = "Which integral gives the area of the region"

# The quarter turns by which a picture with cos θ is rotated, with the trig term that does it.
TURNS = {
    Fraction(0): (1, r"\cos\theta"),
    Fraction(1): (-1, r"\cos\theta"),
    Fraction(1, 2): (1, r"\sin\theta"),
    Fraction(-1, 2): (-1, r"\sin\theta"),
}


def _half(a: Fraction, b: Fraction, inside: str) -> str:
    return rf"\frac{{1}}{{2}}\int_{{{pi_times(a)}}}^{{{pi_times(b)}}} {inside} \, d\theta"


def _whole(a: Fraction, b: Fraction, inside: str) -> str:
    return rf"\int_{{{pi_times(a)}}}^{{{pi_times(b)}}} {inside} \, d\theta"


def _square(r: str) -> str:
    return rf"\left({r}\right)^{{2}}"


def _difference(outer: str, inner: str) -> str:
    return rf"\left({_square(outer)} - {_square(inner)}\right)"


def _sum(a: int, b: int, term: str, sign: int) -> str:
    return mathwrite.signed_sum([(a, ""), (sign * b, term)])


# -- t1 --------------------------------------------------------------------------


def _e_outside(rng: Random) -> Draft:
    """Inside the limaçon and outside the circle, or the reverse; two sizes of bulge."""
    a = rng.randint(2, 9)
    b, c = rng.sample(range(1, a + 1), 2)
    turn = rng.choice(tuple(TURNS))
    sign, term = TURNS[turn]
    half = Fraction(1, 2)
    rows = []
    for outside, bulge in ((0, b), (1, b), (0, c), (1, c)):
        curve = _sum(a, bulge, term, sign)
        if outside:
            answer = _half(turn + half, turn + 3 * half, _difference(str(a), curve))
            words = rf"inside \(r = {a}\) and outside \(r = {curve}\)?"
        else:
            answer = _half(turn - half, turn + half, _difference(curve, str(a)))
            words = rf"inside \(r = {curve}\) and outside \(r = {a}\)?"
        rows.append(
            Row(
                (outside, int(bulge == c)),
                [f"{WHICH} {words}"],
                answer,
                work(
                    "Find where the two curves meet, then take half the integral of the outer "
                    "square less the inner square.",
                    answer,
                ),
            )
        )
    words = [
        (
            "This is the region inside the circle and outside the other curve.",
            "This is the region inside the other curve and outside the circle.",
            "wrong-region",
        ),
        (
            rf"This is for \(r = {_sum(a, c, term, sign)}\).",
            rf"This is for \(r = {_sum(a, b, term, sign)}\).",
            None,
        ),
    ]
    return square(
        rng, rows, words, "Outer square less inner square, over the angles of the region."
    )


def _regions(first: str, second: str) -> tuple:
    """The words for the four regions of two curves."""
    return (
        rf"inside both \(r = {first}\) and \(r = {second}\)",
        rf"inside \(r = {first}\) and outside \(r = {second}\)",
        rf"inside \(r = {second}\) and outside \(r = {first}\)",
        rf"inside \(r = {first}\), inside \(r = {second}\), or inside both",
    )


def _four(rng: Random, curves: tuple[str, str], answers: list[str]) -> Draft:
    names = _regions(*curves)
    said = [rf"This is the region {name}." for name in names]
    rows = [
        Asked(
            [f"{WHICH} {name}?"],
            answer,
            text,
            "wrong-region",
            work(
                "Along each ray, decide which curve bounds the region, and split where that "
                "changes.",
                answer,
            ),
        )
        for name, answer, text in zip(names, answers, said)
    ]
    return asked(rng, rows, "Each piece is bounded by the curve that limits the region there.")


def _scaled(a: int, inside: str) -> str:
    return inside if a == 1 else rf"{a}{inside}"


def _cardioid(a: int, sign: int, term: str) -> str:
    return _scaled(a, rf"\left(1 {'+' if sign > 0 else '-'} {term}\right)")


def _m_disc(rng: Random) -> Draft:
    """A circle about the pole and a cardioid that crosses it a quarter turn from its axis."""
    a = rng.randint(1, 12)
    turn = rng.choice(tuple(TURNS))
    sign, term = TURNS[turn]
    circle, heart = str(a), _cardioid(a, sign, term)
    half = Fraction(1, 2)
    near_side, far_side = (turn - half, turn + half), (turn + half, turn + 3 * half)
    answers = [
        _half(*near_side, _square(circle)) + " + " + _half(*far_side, _square(heart)),
        _half(*far_side, _difference(circle, heart)),
        _half(*near_side, _difference(heart, circle)),
        _half(*near_side, _square(heart)) + " + " + _half(*far_side, _square(circle)),
    ]
    return _four(rng, (circle, heart), answers)


def _through_pole(a: int, sign: int, term: str) -> str:
    return f"{'' if sign > 0 else '-'}{3 * a}{term}"


def _h_ending(rng: Random) -> Draft:
    """r = 3a cos θ and r = a(1 + cos θ): the circle ends at a quarter turn, the cardioid not."""
    a = rng.randint(1, 8)
    turn = rng.choice(tuple(TURNS))
    sign, term = TURNS[turn]
    circle, heart = _through_pole(a, sign, term), _cardioid(a, sign, term)
    third, half = Fraction(1, 3), Fraction(1, 2)
    core = (turn - third, turn + third)
    answers = [
        _half(*core, _square(heart)) + " + " + _whole(turn + third, turn + half, _square(circle)),
        _half(*core, _difference(circle, heart)),
        _whole(turn + third, turn + 1, _square(heart))
        + " - "
        + _whole(turn + third, turn + half, _square(circle)),
        _half(*core, _square(circle)) + " + " + _whole(turn + third, turn + 1, _square(heart)),
    ]
    return _four(rng, (circle, heart), answers)


CHOICE_FORMS = {"easy": (_e_outside,), "medium": (_m_disc,), "hard": (_h_ending,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

TIMES_PI = r"The area is \(k\pi\). What is k?"
TIMES_CUBE = r"The area is \(k\pi^{3}\). What is k?"
TIMES_REST = r"The area is \(k\left(\pi - 2\right)\). What is k?"
TIMES_ANGLE = (
    r"What is the least \(\theta > 0\) at which the two curves have the same r? The angle is "
    r"\(k\pi\). What is k?"
)


def _e_ring(rng: Random) -> Draft:
    inner, outer = sorted(rng.sample(range(1, 10), 2))
    start = Fraction(rng.randint(0, 3), 2)
    size = rng.choice((Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(3, 2)))
    end = start + size
    key = Fraction(outer**2 - inner**2) * size / 2
    mistakes = [
        (
            (outer - inner) ** 2 * size / 2,
            "Square each radius before subtracting.",
            "square-of-difference",
        ),
        (2 * key, r"The formula has a factor \(\frac{1}{2}\).", "wrong-limits"),
        (
            Fraction(outer**2) * size / 2,
            "The inner sector has not been taken away.",
            "wrong-region",
        ),
        ((outer - inner) * size, "This uses the radii without squaring.", "square-of-difference"),
    ]
    return typed(
        [
            rf"A region lies outside \(r = {inner}\) and inside \(r = {outer}\), for "
            rf"\({pi_times(start)} \le \theta \le {pi_times(end)}\).",
            TIMES_PI,
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Half the integral of the outer square less the inner square.",
            rf"\frac{{1}}{{2}}\left({outer}^{{2}} - {inner}^{{2}}\right) \cdot {pi_times(size)} = "
            rf"{pi_times(key)}",
        ),
        identity=f"ring {inner} {outer} {start} {size}",
    )


def _e_spirals(rng: Random) -> Draft:
    m, n = sorted(rng.sample(range(1, 10), 2))
    s = rng.choice((1, 2))
    key = Fraction((n * n - m * m) * s**3, 6)
    mistakes = [
        (
            Fraction((n - m) ** 2 * s**3, 6),
            "Square each r before subtracting.",
            "square-of-difference",
        ),
        (2 * key, r"The formula has a factor \(\frac{1}{2}\).", "wrong-limits"),
        (
            Fraction(n * n * s**3, 6),
            "The inner spiral's area has not been taken away.",
            "wrong-region",
        ),
        (Fraction((n - m) * s * s, 2), "The radii have to be squared.", "square-of-difference"),
    ]
    low = mathwrite.term(m, r"\theta")
    high = mathwrite.term(n, r"\theta")
    return typed(
        [
            rf"A region lies between \(r = {low}\) and \(r = {high}\), for "
            rf"\(0 \le \theta \le {pi_times(Fraction(s))}\).",
            TIMES_CUBE,
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Half the integral of the outer square less the inner square.",
            rf"\frac{{1}}{{2}}\int_{{0}}^{{{pi_times(Fraction(s))}}} {n * n - m * m}\theta^{{2}} "
            rf"\, d\theta = {pi_times(key, 3)}",
        ),
        identity=f"spirals {m} {n} {s}",
    )


def _m_hole(rng: Random) -> Draft:
    """A disc about the pole less a disc through the pole."""
    big = rng.randint(2, 12)
    small = rng.randint(1, big)
    term = rng.choice((r"\cos\theta", r"\sin\theta"))
    key = Fraction(big * big) - Fraction(small * small, 4)
    hole = mathwrite.term(small, term)
    mistakes = [
        (
            Fraction(big * big - small * small),
            f"The second circle has diameter {small}, so its radius is half that.",
            "wrong-region",
        ),
        (
            Fraction(big * big) - Fraction(small * small, 2),
            r"The second circle is traced once for \(0 \le \theta \le \pi\).",
            "wrong-limits",
        ),
        (Fraction((big - small) ** 2), "Areas are subtracted, not radii.", "square-of-difference"),
    ]
    return typed(
        [
            rf"A region lies inside \(r = {big}\) and outside \(r = {hole}\).",
            TIMES_PI,
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The second curve is a circle through the pole, inside the first.",
            rf"\pi \cdot {big}^{{2}} - \pi\left(\frac{{{small}}}{{2}}\right)^{{2}} = "
            rf"{pi_times(key)}",
        ),
        identity=f"hole {big} {small} {term}",
    )


def _m_meeting(rng: Random) -> Draft:
    d, k = rng.randint(1, 4), rng.randint(2, 6)
    c = rng.randint(2 * d, 2 * d + 4)
    step, root = rng.choice(((1, Fraction(1, 3)), (0, Fraction(1, 2)), (-1, Fraction(2, 3))))
    term = rf"\cos {k}\theta"
    first = mathwrite.signed_sum([(c, ""), (2 * d, term)])
    second = c + step * d
    key = root / k
    mistakes = [
        (root, rf"This is \({k}\theta\). Divide by {k}.", "wrong-limits"),
        (2 * key, "This is a later meeting.", "missed-points"),
        (root * k, rf"Divide by {k}, do not multiply.", "wrong-limits"),
    ]
    return typed(
        [
            math(rf"r = {first}, \quad r = {second}", display=True),
            TIMES_ANGLE,
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Set the two values of r equal and solve for the cosine.",
            rf"\cos {k}\theta = {mathwrite.number(Fraction(step, 2))}, \quad {k}\theta = "
            rf"{pi_times(root)}, \quad \theta = {pi_times(key)}",
        ),
        identity=f"meeting {first} {second}",
    )


def _h_ending_value(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    turn = rng.choice(tuple(TURNS))
    sign, term = TURNS[turn]
    circle, heart = _through_pole(a, sign, term), _cardioid(a, sign, term)
    parts = (Fraction(5, 4), Fraction(1), Fraction(1, 4), Fraction(5, 2))
    which = rng.randrange(4)
    key = parts[which] * a * a
    name = _regions(circle, heart)[which]
    mistakes = [
        (parts[i] * a * a, "This is another of the four regions of these curves.", "wrong-region")
        for i in range(4)
        if i != which
    ]
    return typed(
        [f"A region lies {name}.", TIMES_PI],
        key,
        mistakes,
        work(
            "The circle ends a quarter turn from its axis and the cardioid goes on, so split the "
            "integral where the curves meet and where the circle ends.",
            rf"\text{{area}} = {pi_times(key)}",
        ),
        identity=f"ending {a} {turn} {which}",
    )


def _h_lens(rng: Random) -> Draft:
    a = rng.randint(2, 40)
    key = Fraction(a * a, 8)
    mistakes = [
        (Fraction(a * a, 4), r"The formula has a factor \(\frac{1}{2}\).", "wrong-limits"),
        (Fraction(a * a, 16), "This is one of the two equal halves.", "wrong-region"),
        (
            Fraction(a * a, 2),
            "Each circle bounds only its own side of the line between them.",
            "wrong-region",
        ),
    ]
    first, second = rf"{a}\cos\theta", rf"{a}\sin\theta"
    return typed(
        [rf"A region lies inside both \(r = {first}\) and \(r = {second}\).", TIMES_REST],
        key,
        mistakes,
        work(
            "Use the sine circle up to a quarter of a half turn, and the cosine circle after it.",
            rf"2 \cdot \frac{{1}}{{2}}\int_{{0}}^{{\frac{{\pi}}{{4}}}} {a * a}\sin^{{2}}\theta "
            rf"\, d\theta = {mathwrite.number(key)}\left(\pi - 2\right)",
        ),
        identity=f"lens {a}",
    )


VALUE_FORMS = {
    "easy": (_e_ring, _e_spirals),
    "medium": (_m_hole, _m_meeting),
    "hard": (_h_ending_value, _h_lens),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _curve(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(theta=t) if expr.variables else expr()


REGIONS = (
    (r"inside both \\\(r = (.*)\\\) and \\\(r = (.*)\\\)", "both"),
    (r"inside \\\(r = (.*)\\\) and outside \\\(r = (.*)\\\)", "less"),
    (r"inside \\\(r = (.*)\\\), inside \\\(r = (.*)\\\), or inside both", "either"),
)


def _named(words: str) -> tuple:
    for pattern, kind in REGIONS:
        if found := re.fullmatch(pattern, words):
            return kind, _curve(found[1]), _curve(found[2])
    raise ValueError(f"a region this does not know: {words!r}")


def _rays(kind: str, first, second) -> mpmath.mpf:
    """The area, from how far each curve's region reaches along every ray from the pole. A curve
    that passes through the pole reaches nowhere along a ray on which its r is negative."""

    def size(t):
        u, v = max(first(t), 0), max(second(t), 0)
        if kind == "both":
            return min(u, v) ** 2
        if kind == "either":
            return max(u, v) ** 2
        return max(u * u - v * v, 0)

    # Every corner of these regions is at a multiple of a twelfth of a half turn.
    breaks = [mpmath.pi * i / 12 for i in range(25)]
    return mpmath.quad(size, breaks, maxdegree=5) / 2


def _solve_which(q: Printed) -> list[str]:
    words = fit(WHICH + r" (.*)\?", plain_text(q.stem))[1]
    with mpmath.workdps(20):
        truth = _rays(*_named(words))
        found = []
        for identifier, content in q.options:
            value = mathread.read_expr(content[0]["tex"])()
            if near(value, truth, "1e-8"):
                found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-9"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _solve_value(q: Printed):
    question = plain_text(q.stem[1:])
    with mpmath.workdps(20):
        if question == TIMES_ANGLE:
            found = fit(r"r = (.*), \\quad r = (.*)", q.stem[0]["tex"])
            first, second = _curve(found[1]), _curve(found[2])
            gap = lambda t: first(t) - second(t)  # noqa: E731
            step = mpmath.pi / 360
            low = mpmath.mpf("1e-6")
            while gap(low) * gap(low + step) > 0:
                low += step
                if low > 7:
                    raise ValueError("they never meet")
            return _rational(mpmath.findroot(gap, (low, low + step), solver="anderson") / mpmath.pi)
        lead = plain_text(q.stem[:1])
        if question == TIMES_PI and (
            found := re.fullmatch(
                r"A region lies outside \\\(r = (\d+)\\\) and inside \\\(r = (\d+)\\\), for "
                r"\\\((.*) \\le \\theta \\le (.*)\\\)\.",
                lead,
            )
        ):
            inner, outer = int(found[1]), int(found[2])
            a, b = (mathread.read_expr(found[i])() for i in (3, 4))
            total = mpmath.quad(lambda t: (outer**2 - inner**2) / mpmath.mpf(2), [a, b])
            return _rational(total / mpmath.pi)
        if question == TIMES_CUBE:
            found = fit(
                r"A region lies between \\\(r = (.*)\\\) and \\\(r = (.*)\\\), for "
                r"\\\(0 \\le \\theta \\le (.*)\\\)\.",
                lead,
            )
            low, high = _curve(found[1]), _curve(found[2])
            end = mathread.read_expr(found[3])()
            total = mpmath.quad(lambda t: (high(t) ** 2 - low(t) ** 2) / 2, [0, end])
            return _rational(total / mpmath.pi**3)
        area = _rays(*_named(fit(r"A region lies (.*)\.", lead)[1]))
        if question == TIMES_REST:
            return _rational(area / (mpmath.pi - 2))
        if question == TIMES_PI:
            return _rational(area / mpmath.pi)
    raise ValueError("a question this does not know")


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium", "hard"),
        _which,
        _solve_which,
        est_seconds={"easy": 60, "medium": 80, "hard": 120},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 60, "medium": 90, "hard": 150},
        author=AUTHOR,
    ),
]
