r"""Variants for Calculus BC, ``bc-u9-polar-derivative``: slopes of polar curves.

``t1`` asks for the derivative of x or y with respect to the angle, or what the signs of r and
dr/dθ say (easy), and for a tangent line (medium). Each form has four related questions whose
answers are the options. ``t2`` asks for a number: dr/dθ, dx/dθ or dy/dθ at an angle (easy), a
slope or a rate in time (medium), and the greatest distance from the origin or the slope of a
spiral (hard). ``draw`` differentiates x = r cos θ and y = r sin θ by the product rule.

The solvers read only the printed question. They differentiate r cos θ and r sin θ numerically,
and search a curve's distance from the origin on a fine grid.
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
    plain_text,
)
from apcy.trainer.templates.bc._b549_draw import Asked, asked, pi_times, shown
from apcy.trainer.templates.bc._b549_read import fit, near
from apcy.trainer.templates.bc._shared import drawn, nonzero, tidy, typed, unprinted, work

SKILL = "bc-u9-polar-derivative"
AUTHOR = "sonnet-5.6"

PARTS = r"\(x = r\cos\theta\) and \(y = r\sin\theta\)."


def _wave(kind: str, k: int) -> str:
    return rf"\{kind} {mathwrite.term(k, chr(92) + 'theta')}"


def _curve(a: int, b: int, kind: str, k: int) -> str:
    return mathwrite.signed_sum([(a, ""), (b, _wave(kind, k))])


def _slope_of_r(b: int, kind: str, k: int) -> tuple[int, str]:
    """dr/dθ as a coefficient and a factor."""
    if kind == "sin":
        return b * k, _wave("cos", k)
    return -b * k, _wave("sin", k)


def _with(factor: str, other: str) -> str:
    """``factor`` times cos θ or sin θ."""
    if factor == rf"\{other} \theta":
        return rf"\{other}^{{2}}\theta"
    return rf"{factor}\{other}\theta"


def _derivative(axis: str, a: int, b: int, kind: str, k: int) -> str:
    """dx/dθ or dy/dθ, unexpanded."""
    coefficient, factor = _slope_of_r(b, kind, k)
    r = _curve(a, b, kind, k)
    outer, sign = ("cos", -1) if axis == "x" else ("sin", 1)
    turned = "sin" if axis == "x" else "cos"
    return tidy(
        mathwrite.signed_sum(
            [(coefficient, _with(factor, outer)), (sign, rf"\left({r}\right)\{turned}\theta")]
        )
    )


# -- t1 --------------------------------------------------------------------------


def _e_rate(rng: Random) -> Draft:
    """dx/dθ or dy/dθ, for a curve with a cosine or with a sine."""
    a, b, k = nonzero(rng, -5, 5), nonzero(rng, -5, 5), rng.choice((2, 3, 4))
    rows = []
    for axis in ("x", "y"):
        for kind in ("cos", "sin"):
            r = _curve(a, b, kind, k)
            answer = _derivative(axis, a, b, kind, k)
            rows.append(
                Asked(
                    [
                        "For the polar curve below, " + PARTS,
                        shown(rf"r = {r}"),
                        rf"Which of these is \(\frac{{d{axis}}}{{d\theta}}\)?",
                    ],
                    answer,
                    rf"This is \(\frac{{d{axis}}}{{d\theta}}\) for \(r = {r}\).",
                    "r-not-y",
                    work(
                        "Use the product rule on r times the cosine or the sine.",
                        rf"\frac{{d{axis}}}{{d\theta}} = {answer}",
                    ),
                )
            )
    return asked(rng, rows, "The product rule: each factor is differentiated once.")


MOTION = (
    (1, 1, r"\(r > 0\) and \(r\) is increasing, so the point is moving away from the origin."),
    (1, -1, r"\(r > 0\) and \(r\) is decreasing, so the point is moving toward the origin."),
    (-1, 1, r"\(r < 0\) and \(r\) is increasing, so the point is moving toward the origin."),
    (-1, -1, r"\(r < 0\) and \(r\) is decreasing, so the point is moving away from the origin."),
)
ANGLES = tuple(
    Fraction(n, d) for d in (6, 4, 3) for n in range(1, 2 * d) if Fraction(n, d).denominator == d
)


def _e_motion(rng: Random) -> Draft:
    """Four angles of one curve, one for each pair of signs of r and dr/dθ."""
    a, b = nonzero(rng, -4, 4), nonzero(rng, -7, 7)
    kind = rng.choice(("sin", "cos"))
    if abs(b) <= abs(a):
        raise Reject("r keeps one sign")
    by_sign: dict = {}
    for angle in ANGLES:
        t = mpmath.pi * angle.numerator / angle.denominator
        wave = mpmath.sin(t) if kind == "sin" else mpmath.cos(t)
        turn = mpmath.cos(t) if kind == "sin" else -mpmath.sin(t)
        r, slope = a + b * wave, b * turn
        if abs(r) < mpmath.mpf("0.2") or abs(slope) < mpmath.mpf("0.2"):
            continue
        by_sign.setdefault((int(mpmath.sign(r)), int(mpmath.sign(slope))), []).append(angle)
    if len(by_sign) != 4:
        raise Reject("a pair of signs does not occur")
    curve = _curve(a, b, kind, 1)
    rows = []
    for sign_r, sign_slope, sentence in MOTION:
        angle = rng.choice(by_sign[sign_r, sign_slope])
        printed = pi_times(angle)
        rows.append(
            Asked(
                [
                    "A point moves along the polar curve below as the angle increases.",
                    shown(rf"r = {curve}"),
                    rf"Which statement is true at \(\theta = {printed}\)?",
                ],
                {"type": "paragraph", "text": sentence},
                "The sign of r or of dr/dθ at this angle is not the one this needs.",
                "sign-of-r",
                [
                    {
                        "type": "paragraph",
                        "text": rf"Find the signs of \(r\) and \(\frac{{dr}}{{d\theta}}\) at "
                        rf"\(\theta = {printed}\). The distance from the origin is \(|r|\).",
                    },
                    {"type": "paragraph", "text": sentence},
                ],
            )
        )
    return asked(rng, rows, "The distance from the origin is |r|.")


def _line(slope: Fraction, intercept: Fraction) -> str:
    return "y = " + tidy(mathwrite.signed_sum([(slope, "x"), (intercept, "")]))


def _m_tangent(rng: Random) -> Draft:
    """Curves with a cosine at π/2 or 3π/2, with a sine at 0 or π."""
    a, b = rng.randint(1, 9), nonzero(rng, -9, 9)
    if a == abs(b):
        raise Reject("the curve passes the origin here")
    ratio, inverse = Fraction(b, a), Fraction(a, b)
    cases = (
        ("cos", r"\frac{\pi}{2}", _line(ratio, Fraction(a)), (0, a)),
        ("cos", r"\frac{3\pi}{2}", _line(-ratio, Fraction(-a)), (0, -a)),
        ("sin", "0", _line(inverse, -inverse * a), (a, 0)),
        ("sin", r"\pi", _line(-inverse, -inverse * a), (-a, 0)),
    )
    rows = []
    for kind, angle, line, (x0, y0) in cases:
        r = _curve(a, b, kind, 1)
        rows.append(
            Asked(
                [
                    rf"Which is the line tangent to the polar curve \(r = {r}\) at "
                    rf"\(\theta = {angle}\)?"
                ],
                line,
                rf"This is the line for \(r = {r}\) at \(\theta = {angle}\).",
                "r-not-y",
                work(
                    rf"The point is \(\left({x0}, {y0}\right)\), and the slope is "
                    r"\(\frac{dy/d\theta}{dx/d\theta}\) there.",
                    line,
                ),
            )
        )
    return asked(rng, rows, "The point from r, and the slope from the two derivatives.")


CHOICE_FORMS = {"easy": (_e_rate, _e_motion), "medium": (_m_tangent,)}


def _which(rng: Random, level: str) -> Draft:
    return drawn(CHOICE_FORMS[level], rng, level)


# -- t2 --------------------------------------------------------------------------

QUARTERS = (Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2))


def _state(a: int, b: int, kind: str, k: int, angle: Fraction) -> tuple[int, int, int, int]:
    """r, dr/dθ, dx/dθ and dy/dθ at a multiple of π/2."""
    turns = int(angle * 2)
    cos, sin = (1, 0, -1, 0)[turns % 4], (0, 1, 0, -1)[turns % 4]
    inner_cos, inner_sin = (1, 0, -1, 0)[k * turns % 4], (0, 1, 0, -1)[k * turns % 4]
    r = a + b * (inner_sin if kind == "sin" else inner_cos)
    slope = b * k * (inner_cos if kind == "sin" else -inner_sin)
    return r, slope, slope * cos - r * sin, slope * sin + r * cos


def _setup(rng: Random) -> tuple:
    a, b = nonzero(rng, -9, 9), nonzero(rng, -6, 6)
    kind, k = rng.choice(("sin", "cos")), rng.randint(1, 5)
    angle = rng.choice(QUARTERS)
    return a, b, kind, k, angle, pi_times(angle), _curve(a, b, kind, k)


def _e_slope_of_r(rng: Random) -> Draft:
    a, b, kind, k, angle, printed, curve = _setup(rng)
    r, slope, _, _ = _state(a, b, kind, k, angle)
    if not slope:
        raise Reject("flat")
    mistakes = [
        (r, r"This is \(r\) itself.", "r-not-y"),
        (Fraction(slope, k), "The inside brings its derivative.", "missing-term"),
        (-slope, "The sign of the derivative is wrong.", None),
    ]
    return typed(
        [
            math(rf"r = {curve}", display=True),
            rf"What is \(\frac{{dr}}{{d\theta}}\) at \(\theta = {printed}\)?",
        ],
        slope,
        [row for row in mistakes if row[0] != slope],
        work("Differentiate r with the chain rule.", rf"\frac{{dr}}{{d\theta}} = {slope}"),
        identity=f"dr {a} {b} {kind} {k} {angle}",
    )


def _e_coordinate(rng: Random) -> Draft:
    a, b, kind, k, angle, printed, curve = _setup(rng)
    r, slope, across, up = _state(a, b, kind, k, angle)
    axis = rng.choice(("x", "y"))
    key, other = (across, up) if axis == "x" else (up, across)
    if not key:
        raise Reject("zero")
    mistakes = [
        (other, "This is the other coordinate.", "upside-down"),
        (slope, r"This is \(\frac{dr}{d\theta}\).", "r-not-y"),
        (-key, "One term of the product rule has the wrong sign.", "missing-term"),
    ]
    return typed(
        [
            math(rf"r = {curve}", display=True),
            rf"For this curve, {PARTS} What is \(\frac{{d{axis}}}{{d\theta}}\) at "
            rf"\(\theta = {printed}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Use the product rule, then put in the angle.",
            rf"\frac{{d{axis}}}{{d\theta}} = {_derivative(axis, a, b, kind, k)} = {key}",
        ),
        identity=f"d{axis} {a} {b} {kind} {k} {angle}",
    )


def _m_slope(rng: Random) -> Draft:
    a, b, kind, k, angle, printed, curve = _setup(rng)
    r, slope, across, up = _state(a, b, kind, k, angle)
    if not across or not up or not slope or not r:
        raise Reject("level, upright or at the origin")
    key = Fraction(up, across)
    mistakes = [
        (Fraction(across, up), r"This is \(\frac{dx}{dy}\).", "upside-down"),
        (slope, r"This is \(\frac{dr}{d\theta}\), not the slope \(\frac{dy}{dx}\).", "r-not-y"),
        (-key, "A sign is lost in one of the two derivatives.", "missing-term"),
    ]
    return typed(
        [
            math(rf"r = {curve}", display=True),
            rf"What is the slope of the curve at \(\theta = {printed}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Divide dy/dθ by dx/dθ.",
            rf"\frac{{dy}}{{dx}} = \frac{{{up}}}{{{across}}} = {mathwrite.number(key)}",
        ),
        identity=f"slope {a} {b} {kind} {k} {angle}",
    )


def _m_rate(rng: Random) -> Draft:
    a, b, kind, k, angle, printed, curve = _setup(rng)
    r, slope, across, up = _state(a, b, kind, k, angle)
    speed = rng.randint(2, 9)
    axis = rng.choice(("x", "y", "r"))
    part = {"x": across, "y": up, "r": slope}[axis]
    key = speed * part
    if not key:
        raise Reject("zero")
    mistakes = [(part, r"Multiply by \(\frac{d\theta}{dt}\).", "missing-term")]
    mistakes += [
        (speed * value, f"This is d{name}/dt.", "r-not-y")
        for name, value in (("x", across), ("y", up), ("r", slope))
        if name != axis
    ]
    return typed(
        [
            rf"A particle moves along the polar curve \(r = {curve}\) so that "
            rf"\(\frac{{d\theta}}{{dt}} = {speed}\).",
            rf"What is \(\frac{{d{axis}}}{{dt}}\) when \(\theta = {printed}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Differentiate with respect to the angle, then multiply by dθ/dt.",
            rf"\frac{{d{axis}}}{{dt}} = \frac{{d{axis}}}{{d\theta}} \cdot "
            rf"\frac{{d\theta}}{{dt}} = {part} \cdot {speed} = {key}",
        ),
        identity=f"rate {a} {b} {kind} {k} {angle} {speed} {axis}",
    )


def _h_farthest(rng: Random) -> Draft:
    """r = ±(θ^2 - kθ): the distance is |r|, greatest at an end or where r is lowest."""
    k = rng.randint(2, 9)
    end = rng.randint(k // 2 + 1, k + 4)
    sign = rng.choice((1, -1))
    curve = mathwrite.polynomial({2: sign, 1: -sign * k}, r"\theta")
    middle, last = Fraction(k * k, 4), Fraction(end * (end - k))
    key = max(middle, abs(last))
    if middle == abs(last):
        raise Reject("two points as far")
    mistakes = [
        (min(middle, abs(last)), "Another point of the curve is farther.", "sign-of-r"),
        (sign * last, r"This is \(r\) at the last angle, with its sign.", "sign-of-r"),
        (Fraction(k, 2), "This is the angle where dr/dθ is 0, not a distance.", "r-not-y"),
    ]
    return typed(
        [
            math(rf"r = {curve}, \quad 0 \le \theta \le {end}", display=True),
            "What is the greatest distance from the origin to a point of this curve?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "The distance is |r|. Compare the ends with the angle where dr/dθ is 0.",
            rf"\theta = {mathwrite.number(Fraction(k, 2))}: |r| = {mathwrite.number(middle)}, "
            rf"\quad \theta = {end}: |r| = {mathwrite.number(abs(last))}",
        ),
        identity=f"farthest {k} {end} {sign}",
    )


def _h_spiral(rng: Random) -> Draft:
    k = nonzero(rng, -9, 9)
    if abs(k) < 2:
        raise Reject("a slope of 0 or none")
    turn = rng.choice((1, 3, 5, 7))
    angle = Fraction(turn, 4)
    rising = turn in (1, 5)
    key = Fraction(k + 1, k - 1) if rising else Fraction(-(k - 1), k + 1)
    ray = 1 if rising else -1
    mistakes = [
        (1 / key, r"This is \(\frac{dx}{dy}\).", "upside-down"),
        (ray, "This is the slope of the ray from the origin, not of the curve.", "r-not-y"),
        (k, r"This is \(\frac{1}{r}\frac{dr}{d\theta}\).", "r-not-y"),
        (-key, "A sign is lost.", "missing-term"),
    ]
    return typed(
        [
            math(rf"r = e^{{{mathwrite.term(k, chr(92) + 'theta')}}}", display=True),
            rf"What is the slope of the curve at \(\theta = {pi_times(angle)}\)?",
        ],
        key,
        [row for row in mistakes if row[0] != key],
        work(
            "Both derivatives hold the same power of e, which cancels in their quotient.",
            rf"\frac{{dy}}{{dx}} = \frac{{k\sin\theta + \cos\theta}}{{k\cos\theta - "
            rf"\sin\theta}}, \quad k = {k}",
        ),
        identity=f"spiral {k} {turn}",
    )


VALUE_FORMS = {
    "easy": (_e_slope_of_r, _e_coordinate),
    "medium": (_m_slope, _m_rate),
    "hard": (_h_farthest, _h_spiral),
}


def _value(rng: Random, level: str) -> Draft:
    return drawn([unprinted(family) for family in VALUE_FORMS[level]], rng, level)


# -- solving from the printed question ------------------------------------------


def _radius(tex: str):
    expr = mathread.read_expr(tex)
    return lambda t: expr(theta=t)


def _coordinates(r):
    return (lambda t: r(t) * mpmath.cos(t)), (lambda t: r(t) * mpmath.sin(t))


def _angle(tex: str):
    return mathread.read_expr(tex)()


def _solve_which(q: Printed) -> list[str]:
    stem = q.stem
    found = []
    with mpmath.workdps(40):
        lead = plain_text(stem[:1])
        if lead == "For the polar curve below, " + PARTS:
            x, y = _coordinates(_radius(fit(r"r = (.*)", stem[1]["tex"])[1]))
            axis = fit(
                r"Which of these is \\\(\\frac\{d([xy])\}\{d\\theta\}\\\)\?", plain_text(stem[2:])
            )[1]
            part = x if axis == "x" else y
            points = [mpmath.mpf(p) for p in ("0.37", "1.1", "2.9")]
            truths = [mpmath.diff(part, t) for t in points]
            for identifier, content in q.options:
                option = _radius(content[0]["tex"])
                if all(near(option(t), v, "1e-10") for t, v in zip(points, truths)):
                    found.append(identifier)
        elif lead == "A point moves along the polar curve below as the angle increases.":
            r = _radius(fit(r"r = (.*)", stem[1]["tex"])[1])
            at = _angle(
                fit(r"Which statement is true at \\\(\\theta = (.*)\\\)\?", plain_text(stem[2:]))[1]
            )
            # The distance |r| a little before and after the angle.
            h = mpmath.mpf("1e-8")
            away = abs(r(at + h)) > abs(r(at - h))
            rising = r(at + h) > r(at - h)
            wanted = (
                rf"\(r {'>' if r(at) > 0 else '<'} 0\) and \(r\) is "
                rf"{'increasing' if rising else 'decreasing'}, so the point is moving "
                rf"{'away from' if away else 'toward'} the origin."
            )
            found = [i for i, content in q.options if plain_text(content) == wanted]
        else:
            asked_for = fit(
                r"Which is the line tangent to the polar curve \\\(r = (.*)\\\) at "
                r"\\\(\\theta = (.*)\\\)\?",
                lead,
            )
            x, y = _coordinates(_radius(asked_for[1]))
            at = _angle(asked_for[2])
            x0, y0 = x(at), y(at)
            slope = mpmath.diff(y, at) / mpmath.diff(x, at)
            for identifier, content in q.options:
                left, right = mathread.read_equation(content[0]["tex"])
                height = lambda v, left=left, right=right: right(x=v) - left(y=0)  # noqa: E731
                if near(height(x0), y0, "1e-10") and near(height(x0 + 1) - height(x0), slope):
                    found.append(identifier)
    return found


def _rational(value) -> Fraction:
    exact = Fraction(mpmath.nstr(value, 30)).limit_denominator(1000)
    if not near(mpmath.mpf(exact.numerator) / exact.denominator, value, "1e-12"):
        raise ValueError(f"not a simple number: {value}")
    return exact


def _solve_value(q: Printed):
    last = plain_text(q.stem[-1:])
    with mpmath.workdps(40):
        if last == "What is the greatest distance from the origin to a point of this curve?":
            found = fit(r"r = (.*), \\quad 0 \\le \\theta \\le (\d+)", q.stem[0]["tex"])
            r, end = _radius(found[1]), int(found[2])
            return _rational(max(abs(r(mpmath.mpf(i) / 200)) for i in range(end * 200 + 1)))
        if q.stem[0]["type"] != "math-display":
            lead = fit(
                r"A particle moves along the polar curve \\\(r = (.*)\\\) so that "
                r"\\\(\\frac\{d\\theta\}\{dt\} = (\d+)\\\)\.",
                plain_text(q.stem[:1]),
            )
            asked_for = fit(
                r"What is \\\(\\frac\{d([xyr])\}\{dt\}\\\) when \\\(\\theta = (.*)\\\)\?", last
            )
            r = _radius(lead[1])
            x, y = _coordinates(r)
            part = {"x": x, "y": y, "r": r}[asked_for[1]]
            at, speed = _angle(asked_for[2]), int(lead[2])
            return _rational(mpmath.diff(lambda t: part(at + speed * t), 0))
        r = _radius(fit(r"r = (.*)", q.stem[0]["tex"])[1])
        x, y = _coordinates(r)
        if found := re.fullmatch(
            r"What is the slope of the curve at \\\(\\theta = (.*)\\\)\?", last
        ):
            at = _angle(found[1])
            return _rational(mpmath.diff(y, at) / mpmath.diff(x, at))
        if found := re.fullmatch(
            r"What is \\\(\\frac\{dr\}\{d\\theta\}\\\) at \\\(\\theta = (.*)\\\)\?", last
        ):
            return _rational(mpmath.diff(r, _angle(found[1])))
        found = fit(
            r"For this curve, \\\(x = r\\cos\\theta\\\) and \\\(y = r\\sin\\theta\\\)\. What is "
            r"\\\(\\frac\{d([xy])\}\{d\\theta\}\\\) at \\\(\\theta = (.*)\\\)\?",
            last,
        )
        return _rational(mpmath.diff(x if found[1] == "x" else y, _angle(found[2])))


TEMPLATES = [
    Template(
        "t1",
        1,
        ("easy", "medium"),
        _which,
        _solve_which,
        est_seconds={"easy": 50, "medium": 90},
        author=AUTHOR,
    ),
    Template(
        "t2",
        1,
        ("easy", "medium", "hard"),
        _value,
        _solve_value,
        est_seconds={"easy": 45, "medium": 80, "hard": 120},
        author=AUTHOR,
    ),
]
