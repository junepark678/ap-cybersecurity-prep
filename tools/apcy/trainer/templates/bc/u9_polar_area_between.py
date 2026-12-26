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
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import Asked, asked, offered, pi_times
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
    """``r`` squared; a number alone needs no brackets."""
    return f"{r}^{{2}}" if r.isdigit() else rf"\left({r}\right)^{{2}}"


def _difference(outer: str, inner: str) -> str:
    return rf"\left({_square(outer)} - {_square(inner)}\right)"


def _sum(a: int, b: int, term: str, sign: int) -> str:
    return mathwrite.signed_sum([(a, ""), (sign * b, term)])


# -- t1 --------------------------------------------------------------------------


def _e_outside(rng: Random) -> Draft:
    """Inside the circle and outside the limaçon, or the reverse. The options cross the order of
    the two squares with the half of the turn, so the question line alone says which is meant."""
    a = rng.randint(2, 9)
    b = rng.randint(1, a)
    turn = rng.choice(tuple(TURNS))
    sign, term = TURNS[turn]
    half = Fraction(1, 2)
    curve = _sum(a, b, term, sign)
    # Where the limaçon reaches beyond the circle, and where it stays inside.
    beyond, within = (turn - half, turn + half), (turn + half, turn + 3 * half)
    answers = {
        (True, True): _half(*within, _difference(str(a), curve)),
        (True, False): _half(*beyond, _difference(str(a), curve)),
        (False, True): _half(*within, _difference(curve, str(a))),
        (False, False): _half(*beyond, _difference(curve, str(a))),
    }
    circle_outer = rng.random() < 0.5  # inside the circle: its square comes first
    right = (True, True) if circle_outer else (False, False)
    order = (
        r"This takes the squares in the wrong order: the first is for the curve that the region "
        r"is inside."
    )
    angles = "These are the angles on which the other curve is the outer one."
    wrong = []
    for (circle_first, inner_half), tex in answers.items():
        if (circle_first, inner_half) == right:
            continue
        said, trap = [], "wrong-limits"
        if inner_half != right[1]:
            said.append(angles)
        if circle_first != right[0]:
            said.append(order)
            trap = "wrong-region"
        wrong.append((tex, " ".join(said), trap))
    words = (
        rf"inside \(r = {a}\) and outside \(r = {curve}\)"
        if circle_outer
        else rf"inside \(r = {curve}\) and outside \(r = {a}\)"
    )
    return offered(
        [f"{WHICH} {words}?"],
        answers[right],
        "Outer square less inner square, over the angles of the region.",
        wrong,
        work(
            "Find where the two curves meet, then take half the integral of the outer square less "
            "the inner square.",
            answers[right],
        ),
    )


def _regions(first: str, second: str) -> tuple:
    """The words for the four regions of two curves."""
    return (
        rf"inside both \(r = {first}\) and \(r = {second}\)",
        rf"inside \(r = {first}\) and outside \(r = {second}\)",
        rf"inside \(r = {second}\) and outside \(r = {first}\)",
        rf"covered by \(r = {first}\) and \(r = {second}\) together: every point inside at "
        "least one of them",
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


def _cardioid(a: int, sign: int, term: str) -> str:
    inside = f"1 {'+' if sign > 0 else '-'} {term}"
    return inside if a == 1 else rf"{a}\left({inside}\right)"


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


def math_display(tex: str) -> dict:
    return math(tex, display=True)


def _surd(plain: Fraction, root: Fraction) -> str:
    """``plain`` pi plus ``root`` times the root of 3."""
    top, bottom = abs(root.numerator), root.denominator
    size = rf"{'' if top == 1 else top}\sqrt{{3}}"
    printed = size if bottom == 1 else rf"\frac{{{size}}}{{{bottom}}}"
    if not plain:
        return printed if root > 0 else f"-{printed}"
    return f"{pi_times(plain)} {'+' if root > 0 else '-'} {printed}"


def _h_ending_value(rng: Random) -> Draft:
    a = rng.choice((2, 4, 6))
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
    third, half = Fraction(1, 3), Fraction(1, 2)
    eighth = Fraction(a * a, 8)
    # Each integral: its sign in the area, its limits, its body and its value, as a multiple of
    # a^2 / 8 in pi and in the root of 3. An integral from -c to c counts both sides of the axis.
    core = (turn - third, turn + third)
    heart2, circle2 = _square(heart), _square(circle)
    over_core_heart = (core, heart2, 4, 9, True)
    over_core_circle = (core, circle2, 12, 9, True)
    tail_circle = ((turn + third, turn + half), circle2, 6, -9, False)
    tail_heart = ((turn + third, turn + 1), heart2, 8, -9, False)
    pieces = (
        ((1, over_core_heart), (1, tail_circle)),
        ((1, over_core_circle), (-1, over_core_heart)),
        ((1, tail_heart), (-1, tail_circle)),
        ((1, over_core_circle), (1, tail_heart)),
    )[which]
    lines = []
    total = [Fraction(0), Fraction(0)]
    for way, ((low, high), body, plain, root, doubled) in pieces:
        value = (plain * eighth, root * eighth)
        total = [total[0] + way * value[0], total[1] + way * value[1]]
        integral = (_half if doubled else _whole)(low, high, body)
        lines.append(rf"{integral} = {_surd(*value)}")
    if total != [key, 0]:
        raise Reject("the pieces do not add up")
    signs = "-" if pieces[1][0] < 0 else "+"
    return typed(
        [f"A region is {name}.", TIMES_PI],
        key,
        mistakes,
        [
            paragraph(
                rf"The curves meet at \(\theta = {pi_times(turn - third)}\) and "
                rf"\(\theta = {pi_times(turn + third)}\), and the circle ends a quarter turn from "
                rf"its axis while the cardioid goes on. The area is the first integral below "
                rf"{'less' if signs == '-' else 'plus'} the second; an integral written without "
                r"the one half stands for the two equal parts on both sides of the axis."
            ),
            *(math_display(line) for line in lines),
            math_display(rf"\text{{area}} = {pi_times(key)}"),
        ],
        identity=f"ending {turn} {which}",
    )


def _h_lens(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    across, up = rng.choice((1, -1)), rng.choice((1, -1))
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
    first = f"{'' if across > 0 else '-'}{a}\\cos\\theta"
    second = f"{'' if up > 0 else '-'}{a}\\sin\\theta"
    return typed(
        [rf"A region is inside both \(r = {first}\) and \(r = {second}\).", TIMES_REST],
        key,
        mistakes,
        work(
            "The two circles are mirror images in the line halfway between their diameters, so "
            "the area is twice the part that the sine circle bounds, from its zero to that line.",
            rf"2 \cdot \frac{{1}}{{2}}\int_{{0}}^{{\frac{{\pi}}{{4}}}} {a * a}\sin^{{2}}\theta "
            rf"\, d\theta = {mathwrite.number(key)}\left(\pi - 2\right)",
        ),
        identity=f"lens {across} {up}",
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
    (
        r"covered by \\\(r = (.*)\\\) and \\\(r = (.*)\\\) together: every point inside at "
        r"least one of them",
        "either",
    ),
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
        area = _rays(*_named(fit(r"A region (?:is|lies) (.*)\.", lead)[1]))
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
        est_seconds={"easy": 60, "medium": 90, "hard": 240},
        count={"easy": 40, "medium": 40, "hard": 20},
        author=AUTHOR,
    ),
]
