r"""Variants for Calculus BC, ``bc-u9-polar-area``: the area inside one polar curve.

Every question names its region: the inside of a curve without loops, the sector between two
rays, one petal or all of them, the inner or the outer loop of a limaçon, the part between the two
loops, one loop of r^2 = ... or both. ``t1`` asks which integral gives the area: a circle through
the pole or a curve without a loop (easy), one petal or a whole rose (medium), a loop of a limaçon
(hard). ``t2`` asks for the area: a circle or a sector (easy), a petal or a whole limaçon
(medium), and r^2 = ... or the loops of a limaçon (hard). ``draw`` uses the antiderivative of
r^2/2.

The solvers read only the printed curve and region. They find where r is 0 and how far round the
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

from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import (
    Draft,
    Printed,
    Reject,
    Template,
    math,
    paragraph,
    plain_text,
)
from apcy.trainer.templates.bc._shared import drawn, tidy, typed, work

SKILL = "bc-u9-polar-area"
AUTHOR = "sonnet-5.6"

HALF = r"\frac{1}{2}"
WHICH = "Which integral gives the area of this region?"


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
    body = rf"\left({curve.tex}\right)^{{2}}" if square else curve.tex
    head = HALF if half else ""
    return rf"{head}\int_{{{angle(low)}}}^{{{angle(high)}}} {body} \, d\theta"


@lru_cache(maxsize=None)
def _value(tex: str) -> str:
    return mpmath.nstr(mathread.read_expr(tex)(), 20)


# -- t1: which integral ----------------------------------------------------------

# The four options are always two pairs of limits, each with and without the one half. The
# question decides which limits are right and whether the half belongs, and the wrong limits are
# the shorter pair about as often as the longer one, so the options alone do not give the key.


def _asked(
    rng: Random,
    words: str,
    curve: Curve,
    key: tuple,
    wrong: list[tuple],
    note: str,
    identity: str,
    square: bool = True,
    short_share: float = 0.5,
) -> Draft:
    """``key``: ``(low, high, half)``. ``wrong``: other limits ``(low, high, why, trap)``."""
    low, high, half = key
    right = integral(curve, low, high, half, square)
    unhalved = integral(curve, low, high, not half, square)
    taken = [mpmath.mpf(_value(right)), mpmath.mpf(_value(unhalved))]
    usable = []
    for a, b, feedback, trap, *other in wrong:
        # ``other`` is an integrand of its own: the given r^2, squared again.
        squared = other[0] if other else square
        values = [mpmath.mpf(_value(integral(curve, a, b, h, squared))) for h in (True, False)]
        if abs(values[0]) < mpmath.mpf("1e-9"):
            continue
        if any(abs(v - t) < mpmath.mpf("1e-9") for v in values for t in taken):
            continue  # an equal value would be a second right answer
        usable.append((a, b, feedback, trap, squared))
    shorter = [row for row in usable if row[1] - row[0] < high - low]
    others = [row for row in usable if row not in shorter]
    group = shorter if shorter and (not others or rng.random() < short_share) else others
    if not group:
        raise Reject("no other limits")
    a, b, feedback, trap, squared = rng.choice(group)
    factor = (
        r"The \(\frac{1}{2}\) is missing: these limits already sweep the whole region."
        if half
        else "These limits cover one of two matching halves, so halving again gives half the area."
    )
    pool = [
        (unhalved, factor, "one-half"),
        (integral(curve, a, b, half, squared), feedback, trap),
        (
            integral(curve, a, b, not half, squared),
            f"{feedback} The factor in front is wrong as well.",
            trap,
        ),
    ]
    for tex in (right, *(row[0] for row in pool)):
        tidy(tex)
    if half:
        why = "Half the integral of r squared, over limits that sweep the region exactly once."
    else:
        why = (
            "Half the integral of r squared over one of two matching halves, then doubled: the "
            "2 and the one half cancel."
        )
    return Draft(
        stem=[paragraph(words), paragraph(WHICH)],
        answer=distract.choices(right, pool, why=why, show=math, rng=rng),
        explanation=[
            paragraph(note),
            *([] if half else [paragraph(DOUBLED)]),
            math(right, display=True),
        ],
        identity=identity,
    )


F = Fraction
SHORT = r"These limits stop short: \(r\) is not back to 0 at the upper limit."
TWICE = "These limits take the curve round twice."
DOUBLED = (
    r"The limits here cover one of two matching halves of the region. Doubling that half cancels "
    r"the \(\frac{1}{2}\)."
)
PAST_CLOSED = "These limits run on after the curve has closed, so part of it is counted twice."


def _e_circle(rng: Random) -> Draft:
    a = rng.randint(2, 30)
    name = rng.choice(("cos", "sin"))
    if (a, name) == (5, "sin"):
        raise Reject("the sheet's worked example")
    curve = Curve(mathwrite.term(a, trig(name)))
    if name == "cos":
        full, side = (F(-1, 2), F(1, 2), True), (F(0), F(1, 2), False)
        short = [(F(-1, 4), F(1, 4)), (F(0), F(1, 4))]
    else:
        full, side = (F(0), F(1), True), (F(0), F(1, 2), False)
        short = [(F(1, 4), F(3, 4)), (F(0), F(1, 4))]
    wrong = [(a_, b_, SHORT, "wrong-limits") for a_, b_ in short]
    wrong.append((F(0), F(3, 2), PAST_CLOSED, "wrong-limits"))
    wrong.append((F(0), F(2), TWICE, "wrong-limits"))
    return _asked(
        rng,
        rf"Let \(R\) be the region inside the curve \(r = {curve.tex}\).",
        curve,
        rng.choice((full, side)),
        wrong,
        r"The curve is a circle through the pole, traced once as \(\theta\) runs over half a "
        "turn, not a whole one.",
        f"circle {a} {name}",
    )


def _e_loopless(rng: Random) -> Draft:
    a = rng.randint(2, 9)
    b = rng.randint(1, a)
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    curve = limacon(a, b, name, sign)
    full = (F(0), F(2), True)
    if name == "cos":
        side = (F(0), F(1), False)
        wrong = [
            (
                F(0),
                F(1, 2),
                "These limits take only the part in the first quadrant.",
                "wrong-limits",
            ),
            (
                F(-1, 2),
                F(1, 2),
                "These limits take only the part to the right of the y-axis, and the curve is "
                "not the same on the two sides.",
                "wrong-limits",
            ),
        ]
    else:
        side = (F(-1, 2), F(1, 2), False)
        wrong = [
            (
                F(0),
                F(1, 2),
                "These limits take only the part in the first quadrant.",
                "wrong-limits",
            ),
            (
                F(0),
                F(1),
                "These limits take only the part above the x-axis, and the curve is not the "
                "same above and below.",
                "wrong-limits",
            ),
        ]
    wrong.append((F(0), F(3), PAST_CLOSED, "wrong-limits"))
    wrong.append((F(0), F(4), TWICE, "wrong-limits"))
    return _asked(
        rng,
        rf"Let \(R\) be the region inside the curve \(r = {curve.tex}\).",
        curve,
        rng.choice((full, side)),
        wrong,
        r"Here \(r\) is never negative, so the curve goes round the pole once from 0 to \(2\pi\).",
        f"loopless {a} {b} {name} {sign}",
    )


NEXT = "These limits run past the petal into the next one."


def _m_petal(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    name = rng.choice(("cos", "sin"))
    n = rng.choice((2, 3, 4) if name == "cos" else (2, 3))
    curve = Curve(mathwrite.term(a, trig(name, n)))
    step = F(1, 2 * n)
    if name == "cos":
        which = r"the petal that lies along the positive \(x\)-axis"
        full, side = (-step, step, True), (F(0), step, False)
        wrong = [
            (-step / 2, step / 2, SHORT, "wrong-limits"),
            (F(0), step / 2, SHORT, "wrong-limits"),
            (-2 * step, 2 * step, NEXT, "wrong-limits"),
        ]
    else:
        which = "the petal in the first quadrant"
        full, side = (F(0), 2 * step, True), (F(0), step, False)
        wrong = [
            (F(0), step / 2, SHORT, "wrong-limits"),
            (step / 2, 3 * step / 2, SHORT, "wrong-limits"),
            (F(0), 4 * step, NEXT, "wrong-limits"),
        ]
    wrong += [
        (F(0), F(2), "These limits take in every petal.", "wrong-limits"),
        (F(0), F(1), "These limits take in more than one petal.", "wrong-limits"),
    ]
    low, high = full[:2]
    return _asked(
        rng,
        rf"Let \(R\) be the region inside one petal of the curve \(r = {curve.tex}\): {which}.",
        curve,
        rng.choice((full, side)),
        wrong,
        rf"A petal starts and ends at the pole, where \(r = 0\): here at \(\theta = {angle(low)}\) "
        rf"and \(\theta = {angle(high)}\).",
        f"petal {a} {n} {name}",
    )


def _m_rose(rng: Random) -> Draft:
    a = rng.randint(2, 12)
    name = rng.choice(("cos", "sin"))
    n = rng.choice((2, 3, 4, 5))
    curve = Curve(mathwrite.term(a, trig(name, n)))
    once = F(1) if n % 2 else F(2)
    petals = n if n % 2 else 2 * n
    some = "These limits stop before all the petals are drawn."
    wrong = [
        (
            F(0),
            F(1, n),
            "An interval of this width sweeps the area of one petal only.",
            "wrong-limits",
        ),
        (F(0), once / 4, some, "wrong-limits"),
        (F(0), F(1, 2), some, "wrong-limits"),
        (F(0), 3 * once / 2, PAST_CLOSED, "wrong-limits"),
        (F(0), 2 * once, TWICE, "wrong-limits"),
    ]
    return _asked(
        rng,
        rf"Let \(R\) be the region inside all the petals of the curve \(r = {curve.tex}\).",
        curve,
        rng.choice(((F(0), once, True), (F(0), once / 2, False))),
        wrong,
        rf"With \(n = {n}\) the rose has {petals} petals, traced once as \(\theta\) runs from "
        rf"0 to \({angle(once)}\).",
        f"rose {a} {n} {name}",
    )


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
LOOP_WORDS = {
    "inner": r"Let \(R\) be the region inside the inner loop of the curve \(r = {}\).",
    "outer": (
        r"Let \(R\) be the region inside the outer loop of the curve \(r = {}\), the area of the "
        "inner loop included."
    ),
}


def _h_loop(rng: Random) -> Draft:
    which = rng.choice(("inner", "outer"))
    c = rng.randint(1, 8)
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    if (which, c, name, sign) == ("inner", 2, "sin", -1):
        raise Reject("the sheet's worked example")
    curve = limacon(c, 2 * c, name, sign)
    row = LOOPS[name, sign]
    low, high, centre = row[which]
    other = row["outer" if which == "inner" else "inner"]
    wrong = [
        (*other[:2], "These limits trace the other loop.", "loop-mix"),
        (
            *row["trap"],
            r"These limits end where the sine or cosine is 0, not where \(r\) is 0.",
            "loop-mix",
        ),
        (
            F(0),
            F(2),
            "These limits go round both loops, so the small loop is counted again.",
            "loop-mix",
        ),
    ]
    key = rng.choice(((low, high, True), (centre, high, False)))
    # Half as wide as the key's limits, so that every key has a shorter rival.
    start, end = key[:2]
    step = (end - start) / 4
    short = (start + step, end - step) if key[2] else (start, (start + end) / 2)
    wrong.append((*short, SHORT, "wrong-limits"))
    zeros = row["inner"][:2]
    note = (
        rf"The loops meet at the pole, where \(r = 0\): at \(\theta = {angle(zeros[0])}\) and "
        rf"\(\theta = {angle(zeros[1])}\). "
        + (
            r"Between them \(r\) is negative, which draws the inner loop."
            if which == "inner"
            else r"The outer loop is drawn where \(r\) is positive."
        )
    )
    return _asked(
        rng,
        LOOP_WORDS[which].format(curve.tex),
        curve,
        key,
        wrong,
        note,
        f"{which} {c} {name} {sign}",
    )


def _h_lemniscate(rng: Random) -> Draft:
    a = rng.randint(2, 30)
    name = rng.choice(("cos", "sin"))
    both = rng.random() < 0.5
    curve = Curve(mathwrite.term(a, trig(name, 2)), squared=True)
    past = (
        r"These limits run past \(r = 0\) into angles where \(r^{2}\) would be negative, and "
        "there is no curve there."
    )
    if name == "cos":
        low, high = F(-1, 4), F(1, 4)
        wrong = [
            (F(-1, 8), F(1, 8), SHORT, "wrong-limits"),
            (F(-1, 3), F(1, 3), past, "wrong-limits"),
        ]
    else:
        low, high = F(0), F(1, 2)
        wrong = [(F(0), F(1, 3), SHORT, "wrong-limits"), (F(0), F(2, 3), past, "wrong-limits")]
    words = "both loops" if both else "one loop"
    # No limits give more than a whole loop. A rival that squares the given r^2 again is larger,
    # and how often it is used keeps the key off any one place in the order of the values: with
    # one loop it makes the key smallest, with both it makes the key second smallest.
    if rng.random() < (0.35 if both else 0.7):
        again = r"\(r^{2}\) is given already, and here it is squared again."
        wrong = [(low, high, again, "r-not-squared", True)]
    return _asked(
        rng,
        rf"Let \(R\) be the region inside {words} of the curve \(r^{{2}} = {curve.tex}\).",
        curve,
        (low, high, not both),
        wrong,
        r"\(r^{2}\) is given, so it goes into the formula as it stands. One loop lies between "
        rf"\(\theta = {angle(low)}\) and \(\theta = {angle(high)}\), and there are two loops.",
        f"lemniscate {a} {name} {both}",
        square=False,
    )


INTEGRAL_FORMS = {
    "easy": (_e_circle, _e_loopless),
    "medium": (_m_petal, _m_rose),
    "hard": (_h_loop, _h_lemniscate),
}


def _which_integral(rng: Random, level: str) -> Draft:
    return drawn(INTEGRAL_FORMS[level], rng, level)


# -- t2: the area ----------------------------------------------------------------

K_PI = r"The area of \(R\) is \(k\pi\). What is \(k\)?"
K_PI2 = r"The area of \(R\) is \(k\pi^{2}\). What is \(k\)?"
K_PI3 = r"The area of \(R\) is \(k\pi^{3}\). What is \(k\)?"
AREA = r"What is the area of \(R\)?"
LOOPS_ASKED = r"What is the area of \(R\)?"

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
        identity=f"circle {a} {name}",
    )


def _e_area_sector(rng: Random) -> Draft:
    """A sector: r = c theta, r = c sqrt(theta) or r = c sqrt(sin theta) between two rays."""
    kind = rng.choice(("line", "root", "sine"))
    c = rng.randint(1, 12)
    if kind == "line":
        end = rng.choice((Fraction(1), Fraction(1, 2)))
        curve, power = mathwrite.term(c, r"\theta"), 3
        k = Fraction(c * c, 6) * end**3
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (
                Fraction(c, 4) * end**2,
                r"The area formula has \(r^{2}\), not \(r\).",
                "r-not-squared",
            ),
            (
                Fraction(c * c, 2) * end**3,
                r"The integral of \(\theta^{2}\) is \(\frac{\theta^{3}}{3}\).",
                None,
            ),
        ]
        ask = K_PI3
        square = mathwrite.term(c * c, r"\theta^{2}")
        steps = rf"\frac{{1}}{{2}}\int_{{0}}^{{{angle(end)}}} {square} \, d\theta"
    elif kind == "root":
        end = rng.choice((Fraction(1), Fraction(1, 2), Fraction(2)))
        curve, power = mathwrite.term(c, r"\sqrt{\theta}"), 2
        k = Fraction(c * c, 4) * end**2
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (
                k / 2,
                r"One \(\frac{1}{2}\) comes from the formula and one from the integral. There is "
                "no third.",
                "one-half",
            ),
            (Fraction(c, 4) * end**2, r"The \(c\) in front is squared as well.", "r-not-squared"),
        ]
        ask = K_PI2
        square = mathwrite.term(c * c, r"\theta")
        steps = rf"\frac{{1}}{{2}}\int_{{0}}^{{{angle(end)}}} {square} \, d\theta"
    else:
        end = rng.choice((Fraction(1), Fraction(1, 2)))
        curve, power = mathwrite.term(c, r"\sqrt{\sin\theta}"), 0
        k = Fraction(c * c, 1 if end == 1 else 2)
        wrong = [
            (2 * k, r"The factor \(\frac{1}{2}\) is missing.", "one-half"),
            (k / 2, "This is halved twice. The formula has one half only.", "one-half"),
            (
                Fraction(c, 1 if end == 1 else 2),
                r"The \(c\) in front is squared as well.",
                "r-not-squared",
            ),
        ]
        ask = AREA
        square = mathwrite.term(c * c, r"\sin\theta")
        steps = rf"\frac{{1}}{{2}}\int_{{0}}^{{{angle(end)}}} {square} \, d\theta"
    _fresh(k, c, 2, 3, end.numerator, end.denominator)
    tex = rf"\frac{{1}}{{2}}\int_{{0}}^{{{angle(end)}}} \left({curve}\right)^{{2}} \, d\theta"
    powers = {0: "", 2: r"\pi^{2}", 3: r"\pi^{3}"}
    result = mathwrite.term(k, powers[power]) if power else mathwrite.number(k)
    return typed(
        [
            rf"Let \(R\) be the region bounded by the curve \(r = {curve}\) and the rays "
            rf"\(\theta = 0\) and \(\theta = {angle(end)}\).",
            ask,
        ],
        k,
        _numbers(wrong),
        work(
            r"Square \(r\), then integrate half of it from one ray to the other.",
            f"{tex} = {steps} = {result}",
        ),
        identity=f"sector {kind} {c} {end}",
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
        identity=f"petal {a} {n}",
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
        identity=f"loopless {a} {b}",
    )


def _h_area_lemniscate(rng: Random) -> Draft:
    a = rng.randint(2, 60)
    name = rng.choice(("cos", "sin"))
    curve = mathwrite.term(a, trig(name, 2))
    k = Fraction(a, 2)
    _fresh(k, a, 2)
    low, high = (F(-1, 4), F(1, 4)) if name == "cos" else (F(0), F(1, 2))
    mistakes = _numbers(
        [
            (
                a,
                r"This is twice the area: both loops were taken, or the \(\frac{1}{2}\) is "
                "missing.",
                "one-half",
            ),
            (Fraction(a, 4), "This is half of one loop.", "wrong-limits"),
            (
                0,
                r"A whole turn adds up a full wave of \(r^{2}\), which gives 0. There is no curve "
                r"where \(r^{2}\) would be negative.",
                "wrong-limits",
            ),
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
        identity=f"lemniscate value {a} {name}",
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


# (times pi, times the root of 3), for a = 1.
PARTS = {
    "inner": (Fraction(1), Fraction(-3, 2)),
    "outer": (Fraction(2), Fraction(3, 2)),
    "between": (Fraction(1), Fraction(3)),
}
PART_WORDS = {
    "inner": LOOP_WORDS["inner"],
    "outer": LOOP_WORDS["outer"],
    "between": (
        r"Let \(R\) be the region inside the outer loop and outside the inner loop of the curve "
        r"\(r = {}\)."
    ),
}


def _h_area_loops(rng: Random) -> Draft:
    """The key and another of the three parts, each with and without a factor of 2 or of one
    half, so the options alone do not say which part or which factor."""
    c = rng.randint(1, 6)
    name, sign = rng.choice(("cos", "sin")), rng.choice((1, -1))
    part = rng.choice(("inner", "outer", "between"))
    if (part, c, name, sign) == ("inner", 2, "sin", -1):
        raise Reject("the sheet's worked example")
    other = rng.choice([p for p in PARTS if p != part])
    factor = rng.choice((Fraction(2), Fraction(1, 2)))
    curve = limacon(c, 2 * c, name, sign)

    def value(which, times=1) -> str:
        p, q = PARTS[which]
        return _surd(c * c * p * times, c * c * q * times)

    said = {
        "inner": "This is the area inside the inner loop.",
        "outer": "This is the area inside the whole outer loop.",
        "between": "This is the area between the two loops.",
    }
    wrong_factor = (
        r"The \(\frac{1}{2}\) in the area formula is missing, so this is twice too large."
        if factor == 2
        else "This is halved once too often."
    )
    mistakes = [
        (value(part, factor), wrong_factor, "one-half"),
        (value(other), said[other], "loop-mix"),
        (value(other, factor), f"{said[other]} The factor is wrong as well.", "loop-mix"),
    ]
    key = value(part)
    for tex in (key, *(row[0] for row in mistakes)):
        tidy(tex)
    zeros = LOOPS[name, sign]["inner"][:2]
    stem = [PART_WORDS[part].format(curve.tex), AREA]
    return Draft(
        stem=[paragraph(block) for block in stem],
        answer=distract.choices(
            key,
            mistakes,
            why=r"The zeros of \(r\) give the limits of each loop.",
            show=math,
            rng=rng,
        ),
        explanation=work(
            rf"\(r = 0\) at \(\theta = {angle(zeros[0])}\) and \(\theta = {angle(zeros[1])}\). "
            "The inner loop is drawn between them, the outer loop over the rest of the turn. "
            r"Half the integral of \(r^{2}\) gives each, and the part between is their "
            "difference.",
            rf"\text{{inner}} = {value('inner')}",
            rf"\text{{outer}} = {value('outer')}",
            *([rf"\text{{between}} = {value('between')}"] if part == "between" else []),
        ),
        identity=f"loops {part} {c} {name} {sign}",
    )


AREA_FORMS = {
    "easy": (_e_area_circle, _e_area_sector),
    "medium": (_m_area_petal, _m_area_loopless),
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


def _region(words: str):
    """The area of the region that a printed sentence describes."""
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region inside the curve \\\(r = (.*)\\\)\.", words
    ):
        r = _radius(found[1])
        return _half_square(r, 0, _period(r))
    if found := re.fullmatch(
        r"Let \\\(R\\\) be the region bounded by the curve \\\(r = (.*)\\\) and the rays "
        r"\\\(\\theta = 0\\\) and \\\(\\theta = (.*)\\\)\.",
        words,
    ):
        r = _radius(found[1])
        # Just inside the upper ray: a root such as sqrt(sin) is not real a rounding error past pi.
        return _half_square(r, 0, _angle_value(found[2]) * (1 - mpmath.mpf(10) ** -30))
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
        if len(loops) != 2 or not mathread.close(*loops):
            raise ValueError("not two equal loops")
        return loops[0] if found[1] == "one loop" else loops[0] + loops[1]
    raise ValueError(f"a region this does not know: {words!r}")


def _solve_integral(q: Printed) -> list[str]:
    words, asked = q.stem
    if plain_text([asked]) != WHICH:
        raise ValueError("a question this does not know")
    area = _region(plain_text([words]))
    return [
        identifier
        for identifier, content in q.options
        if mathread.close(mathread.read_expr(content[0]["tex"])(), area)
    ]


def _solve_area(q: Printed):
    words, asked = (plain_text([block]) for block in q.stem)
    area = _region(words)
    scale = {K_PI: mpmath.pi, K_PI2: mpmath.pi**2, K_PI3: mpmath.pi**3, AREA: 1}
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
        ("easy", "medium", "hard"),
        draw,
        solve,
        est_seconds=seconds,
        author=AUTHOR,
    )
    for key, draw, solve, seconds in (
        ("t1", _which_integral, _solve_integral, {"easy": 45, "medium": 70, "hard": 90}),
        ("t2", _area, _solve_area, {"easy": 50, "medium": 80, "hard": 150}),
    )
]
