r"""Variants for Calculus BC, ``bc-u9-polar-area``: the area inside one polar curve.

``t1`` asks which integral gives an area. Each set holds the integrals for four regions of one
curve, one of them asked: the whole, a half or a quarter of a curve without loops, and half a petal
up to all the petals of a rose (medium); the loops of a limaçon, halves of them, the part between
and their sum (hard). ``t2`` asks for the area: a circle or a sector (easy), a petal, a whole
limaçon or a piece of one (medium), and r^2 = ... or the loops of a limaçon (hard). ``draw`` uses
the antiderivative of r^2/2.

The solvers read only the printed curve and question. They find where r is 0 and how far round the
curve closes, numerically, choose the arc the words describe, and integrate r^2/2 over it by
quadrature. ``t1`` also evaluates each printed integral by quadrature over its printed limits.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from random import Random

import mpmath

from apcy.trainer import mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import Asked, Row, asked, shown, square
from apcy.trainer.templates.bc._b549_read import fit
from apcy.trainer.templates.bc._shared import drawn, tidy, typed, work

SKILL = "bc-u9-polar-area"
AUTHOR = "sonnet-5.6"

HALF = r"\frac{1}{2}"


# -- printing -----------------------------------------------------------------


def angle(turn: Fraction) -> str:
    """``turn`` times pi, as a limit of integration."""
    turn = Fraction(turn)
    if turn == 0:
        return "0"
    sign, top, bottom = "-" if turn < 0 else "", abs(turn.numerator), turn.denominator
    head = r"\pi" if top == 1 else rf"{top}\pi"
    return sign + (head if bottom == 1 else rf"\frac{{{head}}}{{{bottom}}}")


@dataclass(frozen=True)
class Curve:
    """r as it prints (or r^2, for ``squared``)."""

    tex: str
    squared: bool = False

    def printed(self) -> str:
        return f"r^{{2}} = {self.tex}" if self.squared else f"r = {self.tex}"


def trig(name: str, n: int = 1) -> str:
    return rf"\{name}\theta" if n == 1 else rf"\{name} {n}\theta"


def limacon(a: int, b: int, name: str, sign: int) -> Curve:
    head = mathwrite.term(b, trig(name))
    return Curve(f"{a} {'+' if sign > 0 else '-'} {head}")


def integral(curve: Curve, low, high, half: bool = True, square: bool = True) -> str:
    """The integral over [low pi, high pi] of r^2, or of a given r^2 as it stands."""
    body = rf"\left({curve.tex}\right)^{{2}}" if square else rf"\left({curve.tex}\right)"
    head = HALF if half else ""
    return rf"{head}\int_{{{angle(low)}}}^{{{angle(high)}}} {body} \, d\theta"


@lru_cache(maxsize=None)
def _value(tex: str) -> str:
    return mpmath.nstr(mathread.read_expr(tex)(), 20)


# -- t1: which integral ----------------------------------------------------------

# Each set holds the integrals for four regions of one curve, and one of the four is asked, drawn
# evenly. So every option is the right answer to a question about that curve, and the options alone
# do not say which was asked.

F = Fraction

# The four limacons a(1 + 2 cos) and so on: each loop's limits in turns of pi with the angle of
# its axis, and the limits where the sine or cosine changes sign.
LOOPS = {
    ("cos", 1): {
        "inner": (F(2, 3), F(4, 3), F(1)),
        "outer": (F(-2, 3), F(2, 3), F(0)),
        "trap": (F(1, 2), F(3, 2)),
    },
    ("cos", -1): {
        "inner": (F(-1, 3), F(1, 3), F(0)),
        "outer": (F(1, 3), F(5, 3), F(1)),
        "trap": (F(-1, 2), F(1, 2)),
    },
    ("sin", 1): {
        "inner": (F(7, 6), F(11, 6), F(3, 2)),
        "outer": (F(-1, 6), F(7, 6), F(1, 2)),
        "trap": (F(1), F(2)),
    },
    ("sin", -1): {
        "inner": (F(1, 6), F(5, 6), F(1, 2)),
        "outer": (F(5, 6), F(13, 6), F(3, 2)),
        "trap": (F(0), F(1)),
    },
}


SYMMETRY = "An integral may use the symmetry of the curve."


def _which(rng: Random, curve: Curve, lead: str, rows: list, note: str, square: bool = True):
    """``rows``: ``(question, parts, halved, said, trap, half)``: ``parts`` is a list of
    ``(sign, low, high)`` with the limits in turns of pi, and ``half`` names what limits without
    the one half draw."""
    made = []
    for question, parts, halved, said, trap, half in rows:
        tex = ""
        for sign, low, high in parts:
            term = integral(curve, low, high, halved, square)
            tex += term if not tex else f" {sign} {term}"
        tidy(tex)
        made.append(
            Asked(
                [lead, f"{question} {SYMMETRY}"],
                tex,
                said,
                trap,
                [note, shown(tex)],
                right=(
                    r"Half the integral of \(r^{2}\) over exactly the angles that draw what is "
                    "asked."
                    if halved
                    else f"These limits draw only {half}, one of two matching halves of what is "
                    r"asked. Twice its area cancels the \(\frac{1}{2}\)."
                ),
            )
        )
    values = [sum_of(row.option) for row in made]
    if any(abs(a - b) < mpmath.mpf("1e-9") for i, a in enumerate(values) for b in values[:i]):
        raise Reject("two integrals are equal")
    return asked(rng, made, "This is the integral for the area asked for.")


def sum_of(tex: str):
    """The value of one integral or of two joined by a sign."""
    return mpmath.mpf(_value(tex))


def one(low, high) -> list:
    return [("+", F(low), F(high))]


# For a curve symmetric about one axis: the turns of pi for the whole region (two matching halves,
# so no one half in front), and the four regions as (words, limits, whether halved).
REGIONS = {
    "cos": (
        ("the whole region inside the curve", one(0, 1), False),
        ("the part above the x-axis", one(0, 1), True),
        ("the part to the right of the y-axis", one(0, F(1, 2)), False),
        ("the part in the first quadrant", one(0, F(1, 2)), True),
    ),
    "sin": (
        ("the whole region inside the curve", one(F(-1, 2), F(1, 2)), False),
        ("the part to the right of the y-axis", one(F(-1, 2), F(1, 2)), True),
        ("the part above the x-axis", one(0, F(1, 2)), False),
        ("the part in the first quadrant", one(0, F(1, 2)), True),
    ),
}


# What the limits draw where an integral has no one half in front.
HALVES = {
    ("cos", "the whole region inside the curve"): "the half above the x-axis",
    ("cos", "the part to the right of the y-axis"): "the part in the first quadrant",
    ("sin", "the whole region inside the curve"): "the half to the right of the y-axis",
    ("sin", "the part above the x-axis"): "the part in the first quadrant",
}


def _m_part(rng: Random) -> Draft:
    """The whole region, a half or the quarter in the first quadrant, for r = a + b trig and for
    r^2 = a + b trig without loops."""
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    a = rng.randint(2, 12)
    b = rng.randint(1, a)
    squared = rng.random() < 0.4
    if squared and a == b:
        raise Reject("r is 0 at one angle of a curve given by its square")
    curve = Curve(limacon(a, b, name, sign).tex, squared=squared)
    rows = []
    for words, limits, halved in REGIONS[name]:
        rows.append(
            (
                f"Which integral gives the area of {words}?",
                limits,
                halved,
                f"This is the area of {words}.",
                "wrong-limits",
                HALVES.get((name, words), ""),
            )
        )
    note = (
        ("\\(r^{2}\\) is given, so it goes in as it stands. " if squared else "")
        + "Where the limits cover one of two matching halves of the region asked for, doubling "
        r"cancels the \(\frac{1}{2}\)."
    )
    return _which(
        rng,
        curve,
        rf"Consider the curve \({curve.printed()}\).",
        rows,
        note,
        square=not squared,
    )


def _m_rose(rng: Random) -> Draft:
    """Half a petal, one petal, half of all the petals or all of them."""
    a = rng.randint(2, 12)
    name = rng.choice(("cos", "sin"))
    n = rng.choice((2, 3, 4, 5))
    curve = Curve(mathwrite.term(a, trig(name, n)))
    petal, half = F(1, 2 * n), F(1, 2) if n % 2 else F(1)
    petals = n if n % 2 else 2 * n
    drawn_half = {
        "the area of one petal": "half of one petal, from its axis to where r is 0",
        "the total area of all the petals": "half of the total area of the petals",
    }
    rows = [
        (question, one(0, high), halved, f"This is {words}.", trap, drawn_half.get(words, ""))
        for question, high, halved, words, trap in (
            (
                "Which integral gives half the area of one petal?",
                petal,
                True,
                "half the area of one petal",
                "one-half",
            ),
            (
                "Which integral gives the area inside one petal?",
                petal,
                False,
                "the area of one petal",
                "wrong-limits",
            ),
            (
                "Which integral gives half the total area inside all the petals?",
                half,
                True,
                "half the total area of the petals",
                "one-half",
            ),
            (
                "Which integral gives the total area inside all the petals?",
                half,
                False,
                "the total area of all the petals",
                "wrong-limits",
            ),
        )
    ]
    note = (
        rf"The rose has {petals} equal petals. Half of one petal lies between its axis and "
        rf"\(r = 0\), an angle of \({angle(petal)}\), and \(\theta\) from 0 to \({angle(half)}\) "
        "sweeps half of the total area."
    )
    return _which(rng, curve, rf"Consider the rose \(r = {curve.tex}\).", rows, note)


def _loop_curve(rng: Random) -> tuple:
    c = rng.randint(1, 9)
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    if (c, name, sign) == (2, "sin", -1):
        raise Reject("the sheet's worked example")
    curve = limacon(c, 2 * c, name, sign)
    lead = rf"Consider the curve \(r = {curve.tex}\), which has an inner loop."
    zeros = LOOPS[name, sign]["inner"][:2]
    note = (
        rf"\(r = 0\) at \(\theta = {angle(zeros[0])}\) and \(\theta = {angle(zeros[1])}\): the "
        "inner loop lies between them and the outer loop over the rest of the turn. Each loop is "
        "symmetric, so half of its angles, without the "
        r"\(\frac{1}{2}\), gives its whole area."
    )
    return curve, LOOPS[name, sign], lead, note


def _loop_half(row: dict, which: str) -> list:
    _, high, centre = row[which]
    return one(centre, high)


def _half_loop(row: dict, which: str) -> str:
    _, high, centre = row[which]
    return (
        rf"half of the {which} loop, from \(\theta = {angle(centre)}\) on its axis to "
        rf"\(\theta = {angle(high)}\)"
    )


# "The inner loop included" was read as the two loops' areas added, so the words name the region.
OUTER = "the area of the whole region that the outer loop encloses"


def _h_loop(rng: Random) -> Draft:
    """A loop or half of a loop."""
    curve, row, lead, note = _loop_curve(rng)
    rows = []
    for which, words in (("inner", "the inner loop"), ("outer", "the outer loop")):
        for halved, share in ((False, ""), (True, "half of ")):
            whole = OUTER if which == "outer" else f"the area inside {words}"
            asked_words = f"{share}{whole}"
            rows.append(
                (
                    f"Which integral gives {asked_words}?",
                    _loop_half(row, which),
                    halved,
                    f"This is {asked_words}.",
                    "one-half" if halved else "loop-mix",
                    _half_loop(row, which),
                )
            )
    return _which(rng, curve, lead, rows, note)


# "The sum of the areas inside the two loops" can be read with the outer loop's area taken without
# the inner one, and that reading gives another option. These words leave one reading.
BOTH_LOOPS = f"{OUTER}, plus the area inside the inner loop"


def _h_parts(rng: Random) -> Draft:
    """The two loops, the part between them or the sum of their areas."""
    curve, row, lead, note = _loop_curve(rng)
    inner, outer = _loop_half(row, "inner"), _loop_half(row, "outer")
    less = [outer[0], ("-", *inner[0][1:])]
    more = [outer[0], ("+", *inner[0][1:])]
    halves = f"{_half_loop(row, 'outer')}, and half of the inner loop"
    rows = [
        (
            f"Which integral gives {words}?",
            parts,
            False,
            f"This is {words}.",
            "loop-mix",
            half,
        )
        for words, parts, half in (
            ("the area inside the inner loop", inner, _half_loop(row, "inner")),
            (OUTER, outer, _half_loop(row, "outer")),
            ("the area inside the outer loop and outside the inner loop", less, halves),
            (BOTH_LOOPS, more, halves),
        )
    ]
    return _which(rng, curve, lead, rows, note)


INTEGRAL_FORMS = {
    "medium": (_m_part, _m_rose),
    "hard": (_h_loop, _h_parts),
}


def _which_integral(rng: Random, level: str) -> Draft:
    return drawn(INTEGRAL_FORMS[level], rng, level)


# -- t2: the area ----------------------------------------------------------------

K_PI = r"The area of \(R\) is \(k\pi\). What is \(k\)?"
K_PI2 = r"The area of \(R\) is \(k\pi^{2}\). What is \(k\)?"
K_PI3 = r"The area of \(R\) is \(k\pi^{3}\). What is \(k\)?"
AREA = r"What is the area of \(R\)?"

HALVED = "This is twice the area: the one half is missing, or the curve was swept twice."
ONE_HALF = "This is half the area."


def _fresh(key: Fraction, *printed) -> None:
    """A typed answer is not a number that the question prints."""
    if key in printed:
        raise Reject("the answer is printed in the question")


def _numbers(rows: list[tuple]) -> list[tuple]:
    return [(Fraction(v), fb, trap) for v, fb, trap in rows]


def _e_area_circle(rng: Random) -> Draft:
    a = rng.randint(2, 24)
    name = rng.choice(("cos", "sin"))
    curve = mathwrite.term(a, trig(name))
    k = Fraction(a * a, 4)
    _fresh(k, a)
    mistakes = _numbers(
        [
            (
                2 * k,
                "The circle is traced once over half a turn. A whole turn counts it twice.",
                "wrong-limits",
            ),
            (a * a, rf"The diameter of this circle is \({a}\), not the radius.", None),
            (k / 2, ONE_HALF, "one-half"),
        ]
    )
    return typed(
        [rf"Let \(R\) be the region inside the curve \(r = {curve}\).", K_PI],
        k,
        mistakes,
        work(
            rf"The curve is the circle with diameter {a} through the pole, traced once for half "
            "a turn.",
            rf"\frac{{1}}{{2}}\int_{{0}}^{{\pi}} {a * a}\{name}^{{2}}\theta \, d\theta = "
            + mathwrite.term(k, r"\pi"),
        ),
        identity=f"circle area {name}",
    )


def _e_area_sector(rng: Random) -> Draft:
    """A region between two rays: r = c theta, r = c sqrt(theta) or r = c sqrt(sin theta)."""
    kind = rng.choice(("line", "root", "sine"))
    c = rng.randint(1, 12)
    turns = (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2))
    if kind == "sine":
        start, end = rng.choice(((F(0), F(1, 2)), (F(0), F(1)), (F(1, 2), F(1))))
    else:
        start, end = sorted(rng.sample(turns, 2))
    if kind == "line":
        curve, power = mathwrite.term(c, r"\theta"), 3
        k = Fraction(c * c, 6) * (end**3 - start**3)
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (
                Fraction(c * c, 2) * (end**3 - start**3),
                r"The integral of \(\theta^{2}\) is \(\frac{\theta^{3}}{3}\).",
                None,
            ),
            (
                Fraction(c * c, 6) * (end - start) ** 3,
                "The cubes of the two limits are subtracted, not the limits before cubing.",
                None,
            ),
        ]
        ask, inside = K_PI3, mathwrite.term(c * c, r"\theta^{2}")
    elif kind == "root":
        curve, power = mathwrite.term(c, r"\sqrt{\theta}"), 2
        k = Fraction(c * c, 4) * (end**2 - start**2)
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (
                k / 2,
                r"One \(\frac{1}{2}\) comes from the formula and one from the integral. There "
                "is no third.",
                "one-half",
            ),
            (
                Fraction(c, 4) * (end**2 - start**2),
                r"The \(c\) in front is squared as well.",
                "r-not-squared",
            ),
            (
                Fraction(c * c, 4) * (end - start) ** 2,
                "The squares of the two limits are subtracted, not the limits before squaring.",
                None,
            ),
        ]
        ask, inside = K_PI2, mathwrite.term(c * c, r"\theta")
    else:
        curve, power = mathwrite.term(c, r"\sqrt{\sin\theta}"), 0
        k = Fraction(c * c, 1 if (start, end) == (0, 1) else 2)
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (k / 2, "This is halved once too often.", "one-half"),
            (k / c, r"The \(c\) in front is squared as well.", "r-not-squared"),
        ]
        ask, inside = AREA, mathwrite.term(c * c, r"\sin\theta")
    _fresh(k, c, 2, 3, end.numerator, end.denominator, start.numerator, start.denominator)
    limits = rf"\int_{{{angle(start)}}}^{{{angle(end)}}}"
    tex = rf"\frac{{1}}{{2}}{limits} \left({curve}\right)^{{2}} \, d\theta"
    powers = {0: "", 2: r"\pi^{2}", 3: r"\pi^{3}"}
    result = mathwrite.term(k, powers[power]) if power else mathwrite.number(k)
    return typed(
        [
            rf"Let \(R\) be the region bounded by the curve \(r = {curve}\) and the rays "
            rf"\(\theta = {angle(start)}\) and \(\theta = {angle(end)}\).",
            ask,
        ],
        k,
        _numbers(wrong),
        work(
            r"Square \(r\), then integrate half of it from one ray to the other.",
            rf"{tex} = \frac{{1}}{{2}}{limits} {inside} \, d\theta = {result}",
        ),
        identity=f"sector {kind} {start} {end}",
    )


def _m_area_petal(rng: Random) -> Draft:
    a = rng.randint(2, 24)
    n = rng.choice((2, 3, 4, 5, 6))
    name = rng.choice(("cos", "sin"))
    curve = mathwrite.term(a, trig(name, n))
    k = Fraction(a * a, 4 * n)
    _fresh(k, a, n)
    petals = n if n % 2 else 2 * n
    mistakes = _numbers(
        [
            (k * petals, "This is the area of all the petals. One petal is asked.", "wrong-limits"),
            (2 * k, HALVED, "one-half"),
            (k / 2, "This is half a petal: from the axis of the petal to one end.", "wrong-limits"),
            (Fraction(a * a, 2), "These limits are a whole turn, not one petal.", "wrong-limits"),
            (
                Fraction(a * a, 4),
                rf"The {n} in \({n}\theta\) narrows the petal: its limits are {n} times closer.",
                "wrong-limits",
            ),
        ]
    )
    return typed(
        [rf"Let \(R\) be the region inside one petal of the curve \(r = {curve}\).", K_PI],
        k,
        mistakes,
        work(
            rf"Two neighboring zeros of \(r\) are \(\frac{{\pi}}{{{n}}}\) apart. Over one "
            "petal the "
            r"average of the squared sine or cosine is \(\frac{1}{2}\).",
            rf"\frac{{1}}{{2}} \cdot {a * a} \cdot \frac{{1}}{{2}} \cdot \frac{{\pi}}{{{n}}} = "
            + mathwrite.term(k, r"\pi"),
        ),
        identity=f"petal area {n}",
    )


def _m_area_loopless(rng: Random) -> Draft:
    a = rng.randint(2, 10)
    b = rng.randint(1, a)
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    curve = limacon(a, b, name, sign)
    k = a * a + Fraction(b * b, 2)
    _fresh(k, a, b)
    mistakes = _numbers(
        [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (
                a * a,
                rf"The \(\{name}^{{2}}\theta\) term was dropped. Its average is "
                rf"\(\frac{{1}}{{2}}\), not 0.",
                None,
            ),
            (
                a * a + b * b,
                rf"The average of \(\{name}^{{2}}\theta\) is \(\frac{{1}}{{2}}\), not 1.",
                None,
            ),
            (k / 2, "This is half the region: the curve needs a whole turn.", "wrong-limits"),
            (k + a * b, r"The middle term integrates to 0 over a whole turn.", None),
        ]
    )
    return typed(
        [rf"Let \(R\) be the region inside the curve \(r = {curve.tex}\).", K_PI],
        k,
        mistakes,
        work(
            r"\(r\) stays at 0 or more, so integrate once round. The middle term integrates "
            "to 0 and "
            "the squared term averages one half.",
            rf"\frac{{1}}{{2}}\int_{{0}}^{{2\pi}} \left({curve.tex}\right)^{{2}} \, d\theta = "
            rf"\left({a * a} + \frac{{{b * b}}}{{2}}\right)\pi = " + mathwrite.term(k, r"\pi"),
        ),
        identity=f"loopless area {F(a, b)}",
    )


def _h_area_lemniscate(rng: Random) -> Draft:
    a = rng.randint(3, 60)
    name = rng.choice(("cos", "sin"))
    n = rng.choice((1, 2, 3, 4, 5, 6))
    curve = mathwrite.term(a, trig(name, n))
    k = Fraction(a, n)
    _fresh(k, a, n, 2)
    low, high = (F(-1, 2 * n), F(1, 2 * n)) if name == "cos" else (F(0), F(1, n))
    mistakes = _numbers(
        [
            (
                2 * k,
                r"This is twice the area of one loop: a second loop was added, or the "
                r"\(\frac{1}{2}\) is missing.",
                "one-half",
            ),
            (k / 2, "This is half of one loop.", "wrong-limits"),
            (
                0,
                r"A whole turn adds up a full wave of \(r^{2}\), which gives 0. There is no curve "
                r"where \(r^{2}\) would be negative.",
                "wrong-limits",
            ),
            (a, r"The integral of the wave also divides by the number inside it.", None),
        ]
    )
    return typed(
        [rf"Let \(R\) be the region inside one loop of the curve \(r^{{2}} = {curve}\).", AREA],
        k,
        mistakes,
        work(
            r"\(r^{2}\) is given, so it goes into the formula as it stands. One loop lies where "
            r"\(r^{2} \ge 0\), between two neighboring zeros.",
            rf"\frac{{1}}{{2}}\int_{{{angle(low)}}}^{{{angle(high)}}} {curve} \, d\theta = "
            rf"{mathwrite.number(k)}",
        ),
        identity=f"r squared area {n} {name}",
    )


# Regions inside r = a + b trig cut off by the axis that the curve is not symmetric about, for
# each function: (words, turns of pi, the sign of the middle term, a quarter of the turn).
PIECES = {
    "sin": (
        ("that lies above the x-axis", (F(0), F(1)), 1, False),
        ("that lies below the x-axis", (F(1), F(2)), -1, False),
        ("that lies in the first quadrant", (F(0), F(1, 2)), 1, True),
        ("that lies in the fourth quadrant", (F(3, 2), F(2)), -1, True),
    ),
    "cos": (
        ("that lies to the right of the y-axis", (F(-1, 2), F(1, 2)), 1, False),
        ("that lies to the left of the y-axis", (F(1, 2), F(3, 2)), -1, False),
        ("that lies in the first quadrant", (F(0), F(1, 2)), 1, True),
        ("that lies in the second quadrant", (F(1, 2), F(1)), -1, True),
    ),
}


def _part_value(a: int, b: int, sign: int, quarter: bool) -> str:
    """(a^2/2 + b^2/4) pi + sign 2ab, or half of that, as TeX."""
    share = Fraction(1, 2) if quarter else 1
    pi = (Fraction(a * a, 2) + Fraction(b * b, 4)) * share
    head = mathwrite.term(pi.numerator, r"\pi")
    head = head if pi.denominator == 1 else rf"\frac{{{head}}}{{{pi.denominator}}}"
    rest = mathwrite.number(2 * a * b * share)
    return f"{head} {'+' if sign > 0 else '-'} {rest}"


def _m_area_part(rng: Random) -> Draft:
    """A half or a quadrant of a limaçon without a loop, on the side where r is larger or
    smaller."""
    name, plus = rng.choice(("cos", "sin")), rng.choice((1, -1))
    a = rng.randint(2, 12)
    b = rng.randint(1, a)
    curve = limacon(a, b, name, plus)
    rows = []
    for where, (low, high), middle, quarter in PIECES[name]:
        value = _part_value(a, b, middle * plus, quarter)
        tidy(value)
        rows.append(
            Row(
                (int(quarter), int(middle < 0)),
                [
                    rf"Let \(R\) be the part of the region inside the curve \(r = {curve.tex}\) "
                    f"{where}.",
                    AREA,
                ],
                value,
                [
                    rf"Integrate half of \(r^{{2}}\) from \(\theta = {angle(low)}\) to "
                    rf"\(\theta = {angle(high)}\).",
                    shown(
                        rf"\frac{{1}}{{2}}\int_{{{angle(low)}}}^{{{angle(high)}}} "
                        rf"\left({curve.tex}\right)^{{2}} \, d\theta = {value}"
                    ),
                ],
            )
        )
    other = "This is the area of the matching piece on the other side of the axis."
    words = [
        (
            "This is the area of a half, and one quadrant is asked.",
            "This is the area of one quadrant, and a half is asked.",
            "wrong-limits",
        ),
        (other, other, "wrong-limits"),
    ]
    return square(
        rng,
        rows,
        words,
        "Half the integral of r squared over the turns that draw the part asked for.",
    )


def _surd(pi: Fraction, root: Fraction) -> str:
    """``pi`` times pi plus ``root`` times the square root of 3."""
    text = ""
    if pi:
        head = mathwrite.term(abs(pi.numerator), r"\pi")
        body = head if pi.denominator == 1 else rf"\frac{{{head}}}{{{pi.denominator}}}"
        text = ("-" if pi < 0 else "") + body
    if root:
        sign = "-" if root < 0 else "+" if text else ""
        top, bottom = abs(root.numerator), root.denominator
        head = r"\sqrt{3}" if top == 1 else rf"{top}\sqrt{{3}}"
        body = head if bottom == 1 else rf"\frac{{{head}}}{{{bottom}}}"
        text = f"{text} {sign} {body}" if text else f"{sign}{body}"
    return text


# (times pi, times the root of 3), for c = 1.
PARTS = {
    "the area inside the inner loop": (Fraction(1), Fraction(-3, 2)),
    OUTER: (Fraction(2), Fraction(3, 2)),
    "the area inside the outer loop and outside the inner loop": (Fraction(1), Fraction(3)),
    BOTH_LOOPS: (Fraction(3), Fraction(0)),
}


def _h_area_loops(rng: Random) -> Draft:
    """The area of one of the loops, of the part between them or of both added."""
    curve, row, lead, _ = _loop_curve(rng)
    c = int(re.match(r"\d+", curve.tex)[0])
    values = {words: _surd(c * c * p, c * c * q) for words, (p, q) in PARTS.items()}
    zeros = row["inner"][:2]
    note = (
        rf"\(r = 0\) at \(\theta = {angle(zeros[0])}\) and \(\theta = {angle(zeros[1])}\). The "
        "inner loop is drawn between them and the outer loop over the rest of the turn. Half the "
        r"integral of \(r^{2}\) gives each."
    )
    rows = []
    for words, value in values.items():
        tidy(value)
        rows.append(
            Asked(
                [lead, f"What is {words}?"],
                value,
                f"This is {words}.",
                "loop-mix",
                [
                    note,
                    shown(
                        rf"\text{{inner}} = {values['the area inside the inner loop']}, \quad "
                        r"\text{outer} = " + values[OUTER]
                    ),
                    shown(value),
                ],
            )
        )
    return asked(rng, rows, "This is the area asked for.")


AREA_FORMS = {
    "easy": (_e_area_circle, _e_area_sector),
    "medium": (_m_area_petal, _m_area_loopless, _m_area_part),
    "hard": (_h_area_lemniscate, _h_area_loops),
}


def _area(rng: Random, level: str) -> Draft:
    return drawn(AREA_FORMS[level], rng, level)


# -- solving from the printed question ------------------------------------------

TAU = 2 * mpmath.pi


def _radius(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(theta=t)


def _zeros(function, low, high) -> list:
    """Every sign change between ``low`` and ``high``, scanned finely."""
    found, previous = [], None
    for i in range(721):
        t = low + (high - low) * i / 720
        value = function(t)
        if abs(value) < mpmath.mpf("1e-30"):
            found.append(t)
            previous = None
            continue
        if previous and previous[1] * value < 0:
            found.append(mpmath.findroot(function, (previous[0], t), solver="anderson"))
        previous = (t, value)
    return found


def _arcs(r) -> list[tuple]:
    """The arcs between neighboring zeros over one turn, starting from the first zero."""
    zeros = _zeros(r, mpmath.mpf("-0.01"), TAU - mpmath.mpf("0.01"))
    if not zeros:
        raise ValueError("the curve never reaches the pole")
    zeros.append(zeros[0] + TAU)
    return list(zip(zeros, zeros[1:]))


def _half_square(r, low, high):
    return mpmath.quad(lambda t: r(t) ** 2 / 2, [low, (low + high) / 2, high])


def _point(r, t) -> tuple:
    value = r(t)
    return value * mpmath.cos(t), value * mpmath.sin(t)


def _close_points(first, second) -> bool:
    return all(abs(a - b) < mpmath.mpf("1e-20") for a, b in zip(first, second))


def _petals(r) -> list[tuple]:
    """One arc for each petal: arcs with the same tip are the same petal traced again."""
    found = []
    for low, high in _arcs(r):
        tip = _point(r, (low + high) / 2)
        if not any(_close_points(tip, other) for other, _ in found):
            found.append((tip, (low, high)))
    return found


def _period(r):
    """pi if the curve is already closed after half a turn, else 2 pi."""
    samples = [mpmath.mpf(k) / 7 for k in range(1, 6)]
    if all(_close_points(_point(r, t), _point(r, t + mpmath.pi)) for t in samples):
        return mpmath.pi
    return TAU


def _loop_areas(r) -> dict:
    arcs = _arcs(r)
    if len(arcs) != 2:
        raise ValueError(f"{len(arcs)} arcs where two loops are expected")
    small, large = sorted(arcs, key=lambda arc: abs(r((arc[0] + arc[1]) / 2)))
    inner, outer = _half_square(r, *small), _half_square(r, *large)
    return {"inner": inner, "outer": outer, "between": outer - inner}


def _angle_value(tex: str):
    return mathread.read_expr(tex)()


# For each part of a curve: the turns of pi that draw it, and the signs of x and y there.
SIDE_TURNS = {
    "above the x-axis": ((0, 1), 0, 1),
    "below the x-axis": ((1, 2), 0, -1),
    "to the right of the y-axis": ((-0.5, 0.5), 1, 0),
    "to the left of the y-axis": ((0.5, 1.5), -1, 0),
    "in the first quadrant": ((0, 0.5), 1, 1),
    "in the second quadrant": ((0.5, 1), -1, 1),
    "in the fourth quadrant": ((1.5, 2), 1, -1),
}


def _side_area(tex: str, squared: bool, words: str):
    """The area of a part cut off by the axes: the radius is checked to draw that part."""
    r = _radius(tex)
    (low, high), x, y = SIDE_TURNS[words]
    low, high = low * mpmath.pi, high * mpmath.pi
    for i in range(1, 12):
        t = low + (high - low) * i / 12
        radius = mpmath.sqrt(r(t)) if squared else r(t)
        across, up = radius * mpmath.cos(t), radius * mpmath.sin(t)
        if radius < 0 or x * across < -1e-30 or y * up < -1e-30:
            raise ValueError("these turns do not draw that part")
    if squared:
        return mpmath.quad(lambda t: r(t) / 2, [low, high])
    return mpmath.quad(lambda t: r(t) ** 2 / 2, [low, high])


def _region(words: str):
    """The area of the region that a printed sentence describes."""
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the part of the region inside the curve \\\(r(\^\{2\})? = (.*)\\\) "
        r"that lies (above the x-axis|below the x-axis|to the right of the y-axis|to the left of "
        r"the y-axis|in the first quadrant|in the second quadrant|in the fourth quadrant)\.",
        words,
    ):
        return _side_area(found[2], bool(found[1]), found[3])
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region inside the curve \\\(r = (.*)\\\)\.", words
    ):
        r = _radius(found[1])
        return _half_square(r, 0, _period(r))
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region bounded by the curve \\\(r = (.*)\\\) and the rays "
        r"\\\(\\theta = (.*)\\\) and \\\(\\theta = (.*)\\\)\.",
        words,
    ):
        r = _radius(found[1])
        low, high = _angle_value(found[2]), _angle_value(found[3])
        if not low < high:
            raise ValueError("the rays are not in order")
        # Just inside the rays: a root such as sqrt(sin) is not real a rounding error past pi.
        nudge = mpmath.mpf(10) ** -30
        return _half_square(r, low + nudge, high - nudge)
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region inside one petal of the curve \\\(r = (.*?)\\\)"
        r"(?:: (the petal that lies along the positive \\\(x\\\)-axis|the petal in the first "
        r"quadrant))?\.",
        words,
    ):
        r = _radius(found[1])
        petals = _petals(r)
        areas = [_half_square(r, *arc) for _, arc in petals]
        if found[2] is None:
            if not all(mathread.close(a, areas[0]) for a in areas):
                raise ValueError("the petals differ")
            return areas[0]
        if "quadrant" in found[2]:
            picked = [a for (tip, _), a in zip(petals, areas) if tip[0] > 0 and tip[1] > 0]
        else:
            picked = [a for (tip, _), a in zip(petals, areas) if tip[0] > 0 and abs(tip[1]) < 1e-20]
        if len(picked) != 1:
            raise ValueError(f"{len(picked)} petals fit the words")
        return picked[0]
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region inside all the petals of the curve \\\(r = (.*)\\\)\.", words
    ):
        r = _radius(found[1])
        return mpmath.fsum(_half_square(r, *arc) for _, arc in _petals(r))
    for part, pattern in (
        (
            "inner",
            r"Let \\\(R\\\) be the region inside the inner loop of the curve \\\(r = (.*)\\\)\.",
        ),
        (
            "outer",
            r"Let \\\(R\\\) be the region inside the outer loop of the curve \\\(r = (.*)\\\), "
            r"the area of the inner loop included\.",
        ),
        (
            "between",
            r"Let \\\(R\\\) be the region inside the outer loop and outside the inner loop of the "
            r"curve \\\(r = (.*)\\\)\.",
        ),
    ):
        if found := re.fullmatch(pattern, words):
            return _loop_areas(_radius(found[1]))[part]
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region inside (one loop|both loops) of the curve "
        r"\\\(r\^\{2\} = (.*)\\\)\.",
        words,
    ):
        square = _radius(found[2])
        zeros = _zeros(square, mpmath.mpf("-1.6"), TAU - mpmath.mpf("1.6"))
        zeros.append(zeros[0] + TAU)
        loops = [
            mpmath.quad(lambda t: square(t) / 2, [low, high])
            for low, high in zip(zeros, zeros[1:])
            if square((low + high) / 2) > 0
        ]
        if not loops or not all(mathread.close(a, loops[0]) for a in loops):
            raise ValueError("the loops are not equal")
        if found[1] == "one loop":
            return loops[0]
        if len(loops) != 2:
            raise ValueError("not two loops")
        return loops[0] + loops[1]
    raise ValueError(f"a region this does not know: {words!r}")


def _rose_share(r, words: str):
    areas = [_half_square(r, *arc) for _, arc in _petals(r)]
    if not all(mathread.close(a, areas[0]) for a in areas):
        raise ValueError("the petals differ")
    return {
        "half the area of one petal": areas[0] / 2,
        "the area inside one petal": areas[0],
        "half the total area inside all the petals": mpmath.fsum(areas) / 2,
        "the total area inside all the petals": mpmath.fsum(areas),
    }[words]


def _loop_share(r, words: str):
    found = (
        fit(
            r"(half of )?the area (inside the inner loop|of the whole region that the outer loop "
            r"encloses)",
            words,
        )
        if not words.startswith("the area inside the outer loop and") and " plus " not in words
        else None
    )
    areas = _loop_areas(r)
    if found:
        area = areas["inner" if found[2] == "inside the inner loop" else "outer"]
        return area / 2 if found[1] else area
    if words == "the area inside the outer loop and outside the inner loop":
        return areas["between"]
    if words == (
        "the area of the whole region that the outer loop encloses, plus the area inside the inner "
        "loop"
    ):
        return areas["inner"] + areas["outer"]
    raise ValueError(f"a part this does not know: {words!r}")


PART_SIDES = {
    "the part above the x-axis": "above the x-axis",
    "the part to the right of the y-axis": "to the right of the y-axis",
    "the part in the first quadrant": "in the first quadrant",
}


def _solved(lead: str, question: str):
    """The area that a lead sentence and a question ask for."""
    if found := re.fullmatch(r"Consider the curve \\\(r(\^\{2\})? = (.*)\\\)\.", lead):
        words = fit(r"Which integral gives the area of (.*)\?", question)[1]
        squared, tex = bool(found[1]), found[2]
        if words == "the whole region inside the curve":
            r = _radius(tex)
            if squared:
                return mpmath.quad(lambda t: r(t) / 2, [0, mpmath.pi, TAU])
            return _half_square(r, 0, _period(r))
        return _side_area(tex, squared, PART_SIDES[words])
    if found := re.fullmatch(r"Consider the rose \\\(r = (.*)\\\)\.", lead):
        words = fit(r"Which integral gives (.*)\?", question)[1]
        return _rose_share(_radius(found[1]), words)
    found = fit(r"Consider the curve \\\(r = (.*)\\\), which has an inner loop\.", lead)
    words = fit(r"(?:Which integral gives|What is) (.*)\?", question)[1]
    return _loop_share(_radius(found[1]), words)


def _solve_integral(q: Printed) -> list[str]:
    lead, question = (plain_text([block]) for block in q.stem)
    area = _solved(lead, question.removesuffix(" An integral may use the symmetry of the curve."))
    right = []
    for identifier, content in q.options:
        tex = content[0]["tex"]
        if mathread.close(mathread.read_expr(tex)(), area):
            right.append(identifier)
    return right


def _solve_area(q: Printed):
    words, asked = (plain_text([block]) for block in q.stem)
    scale = {K_PI: mpmath.pi, K_PI2: mpmath.pi**2, K_PI3: mpmath.pi**3, AREA: 1}
    if words.startswith("Consider the curve"):
        area = _solved(words, asked)
        scale[asked] = 1
    else:
        area = _region(words)
    if asked not in scale:
        raise ValueError("a question this does not know")
    if q.options:
        return [
            identifier
            for identifier, content in q.options
            if mathread.close(mathread.read_expr(content[0]["tex"])(), area)
        ]
    # A quadrature is good to well over 20 digits.
    return mpmath.mpf(mpmath.nstr(area / scale[asked], 20))


TEMPLATES = [
    Template(
        key,
        1,
        tuple(count),
        draw,
        solve,
        est_seconds=seconds,
        author=AUTHOR,
        count=count,
    )
    for key, draw, solve, seconds, count in (
        (
            "t1",
            _which_integral,
            _solve_integral,
            {"medium": 75, "hard": 100},
            {"medium": 40, "hard": 32},
        ),
        (
            "t2",
            _area,
            _solve_area,
            {"easy": 60, "medium": 100, "hard": 150},
            {"easy": 20, "medium": 32, "hard": 20},
        ),
    )
]
